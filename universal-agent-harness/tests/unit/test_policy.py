import asyncio
import os
import socket
import unittest
from unittest.mock import patch

from agent_harness_core.policy import DenyAllPolicy, PolicyDecision
from tests.support.deterministic import (
    NetworkAccessForbidden,
    network_disabled,
    provider_environment_isolated,
)


class DenyAllPolicyTests(unittest.TestCase):
    def test_default_policy_denies_every_intent(self) -> None:
        policy = DenyAllPolicy()

        self.assertIs(asyncio.run(policy.authorize(object(), object())), PolicyDecision.DENY)

    def test_network_attempt_fails_visibly(self) -> None:
        with network_disabled(), self.assertRaises(NetworkAccessForbidden):
            socket.create_connection(("example.invalid", 443))

    def test_provider_credentials_are_absent_from_isolated_fixture(self) -> None:
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-only"}, clear=True):
            with provider_environment_isolated():
                self.assertNotIn("OPENAI_API_KEY", os.environ)
