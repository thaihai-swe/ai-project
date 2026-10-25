import inspect
import unittest

from agent_harness_core import ContentParts, PolicyDecision
from agent_harness_core.api import (
    MAX_METADATA_BYTES,
    MAX_METADATA_ENTRIES,
    AgentRuntime,
    Principal,
    RunInput,
    RunReceipt,
    make_runtime,
)
from agent_harness_core.configuration import HarnessConfig
from agent_harness_core.errors import ResumeUnsupported
from agent_harness_core.policy import DenyAllPolicy
from tests.support.deterministic import DeterministicProvider, deterministic_config


class PublicApiTests(unittest.IsolatedAsyncioTestCase):
    def test_factory_builds_with_direct_core_configuration(self) -> None:
        runtime = make_runtime(HarnessConfig())

        self.assertIsInstance(runtime.policy_engine, DenyAllPolicy)

    def test_start_is_a_separate_typed_operation(self) -> None:
        annotation = inspect.signature(AgentRuntime.start).return_annotation
        self.assertEqual("RunReceipt", annotation)
        self.assertIn("input", inspect.signature(AgentRuntime.start).parameters)
        self.assertTrue(hasattr(AgentRuntime, "subscribe"))
        self.assertTrue(hasattr(AgentRuntime, "get_run"))
        self.assertTrue(hasattr(AgentRuntime, "steer"))
        self.assertTrue(hasattr(AgentRuntime, "cancel"))
        self.assertTrue(hasattr(AgentRuntime, "resume"))
        self.assertEqual("RunInput", RunInput.__name__)
        self.assertEqual("RunReceipt", RunReceipt.__name__)

    def test_run_input_values_are_immutable_typed_content_parts(self) -> None:
        source_metadata = {"trace": "host"}
        run_input = RunInput(Principal("user", "tenant"), ["hello"], metadata=source_metadata)
        source_metadata["trace"] = "changed"

        self.assertEqual(("hello",), run_input.user_content)
        self.assertEqual("host", run_input.metadata["trace"])
        with self.assertRaises(TypeError):
            run_input.metadata["trace"] = "changed"
        self.assertEqual(tuple[str, ...], ContentParts)
        self.assertEqual("deny", PolicyDecision.DENY.value)

    def test_run_input_rejects_string_capabilities_and_oversized_metadata(self) -> None:
        principal = Principal("user", "tenant")
        with self.assertRaises(TypeError):
            RunInput(principal, ("hello",), required_capabilities="read")
        with self.assertRaises(TypeError):
            RunInput(
                principal,
                ("hello",),
                metadata={f"key-{index}": index for index in range(MAX_METADATA_ENTRIES + 1)},
            )
        with self.assertRaises(TypeError):
            RunInput(principal, ("hello",), metadata={"value": "x" * MAX_METADATA_BYTES})

    async def test_ephemeral_resume_is_explicitly_unsupported(self) -> None:
        runtime = make_runtime(HarnessConfig())
        with self.assertRaises(ResumeUnsupported):
            await runtime.resume("run", principal=None, request_id="req")

    async def test_shared_provider_and_config_fixtures_are_repeatable(self) -> None:
        from agent_harness_core.configuration import build_effective_config

        provider = DeterministicProvider(response="fixed")
        first_config = build_effective_config(deterministic_config())
        second_config = build_effective_config(deterministic_config())

        self.assertEqual("fixed", await provider.complete("prompt"))
        self.assertEqual(["prompt"], provider.requests)
        self.assertEqual(first_config.digest, second_config.digest)
