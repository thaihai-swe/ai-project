from __future__ import annotations

from contextlib import contextmanager, ExitStack
from datetime import datetime, timezone
import os
import socket
from unittest.mock import patch


class FixedIdSource:
    def __init__(self, *ids: str) -> None:
        self._ids = iter(ids)

    def new_id(self) -> str:
        return next(self._ids)


class FixedClock:
    def __init__(self, value: datetime) -> None:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("fixed clock value must be timezone-aware")
        self._value = value.astimezone(timezone.utc)

    def now(self) -> datetime:
        return self._value


class DeterministicProvider:
    """In-memory provider fixture; it never reads credentials or opens sockets."""

    def __init__(self, response: str = "deterministic response") -> None:
        self.response = response
        self.requests: list[str] = []

    async def complete(self, prompt: str) -> str:
        self.requests.append(prompt)
        return self.response


def deterministic_config() -> HarnessConfig:
    from agent_harness_core.configuration import HarnessConfig

    return HarnessConfig(values={"provider": "mock", "limits": {"steps": 3}})


class NetworkAccessForbidden(RuntimeError):
    """Raised immediately if a fixture attempts an outbound socket connection."""


def _forbid_network(*args: object, **kwargs: object) -> None:
    raise NetworkAccessForbidden("network access is disabled in the S0 suite")


@contextmanager
def network_disabled():
    with ExitStack() as stack:
        stack.enter_context(patch("socket.create_connection", side_effect=_forbid_network))
        stack.enter_context(patch.object(socket.socket, "connect", _forbid_network))
        stack.enter_context(patch.object(socket.socket, "connect_ex", _forbid_network))
        yield


@contextmanager
def provider_environment_isolated():
    """Run fixture code with an empty environment, including provider credentials."""
    with patch.dict(os.environ, {}, clear=True):
        yield
