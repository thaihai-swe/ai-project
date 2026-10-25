"""Core-only runtime factory and public operation contracts."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
import math
import json
from types import MappingProxyType
from typing import AsyncIterator, Literal, Mapping, Protocol

from .configuration import EffectiveConfig, HarnessConfig, build_effective_config
from .errors import ResumeUnsupported, UnsupportedOperationError
from .identity import Principal
from .policy import DenyAllPolicy, PolicyEngine


ContentParts = tuple[str, ...]
MAX_METADATA_ENTRIES = 64
MAX_METADATA_BYTES = 4096


class RunProfile(StrEnum):
    EPHEMERAL = "ephemeral"
    DURABLE = "durable"


@dataclass(frozen=True)
class RunInput:
    principal: Principal
    user_content: ContentParts
    session_id: str | None = None
    required_capabilities: frozenset[str] = frozenset()
    request_id: str | None = None
    metadata: Mapping[str, str | int | float | bool | None] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.principal, Principal):
            raise TypeError("principal must be supplied by the authenticated host")
        if not isinstance(self.user_content, (tuple, list)) or any(
            not isinstance(part, str) for part in self.user_content
        ):
            raise TypeError("user_content must be a sequence of text content parts")
        if not isinstance(self.metadata, Mapping):
            raise TypeError("metadata must be a mapping of safe scalar values")
        if len(self.metadata) > MAX_METADATA_ENTRIES:
            raise TypeError(f"metadata cannot contain more than {MAX_METADATA_ENTRIES} entries")
        safe_metadata: dict[str, str | int | float | bool | None] = {}
        for key, value in self.metadata.items():
            if not isinstance(key, str) or not key:
                raise TypeError("metadata keys must be non-empty strings")
            if value is not None and not isinstance(value, (str, int, float, bool)):
                raise TypeError("metadata values must be safe scalars")
            if isinstance(value, float) and not math.isfinite(value):
                raise TypeError("metadata numbers must be finite")
            safe_metadata[key] = value
        metadata_size = len(
            json.dumps(
                safe_metadata, sort_keys=True, separators=(",", ":"), ensure_ascii=False
            ).encode("utf-8")
        )
        if metadata_size > MAX_METADATA_BYTES:
            raise TypeError(f"metadata cannot exceed {MAX_METADATA_BYTES} serialized bytes")
        required = self.required_capabilities
        if isinstance(required, str) or not isinstance(required, (tuple, list, set, frozenset)):
            raise TypeError("required_capabilities must be a collection of capability IDs")
        if len(required) > MAX_METADATA_ENTRIES or any(
            not isinstance(capability, str) or not capability.strip() for capability in required
        ):
            raise TypeError("required_capabilities must contain at most 64 non-empty strings")
        object.__setattr__(self, "user_content", tuple(self.user_content))
        object.__setattr__(self, "required_capabilities", frozenset(required))
        object.__setattr__(self, "metadata", MappingProxyType(safe_metadata))


@dataclass(frozen=True)
class RunReceipt:
    run_id: str
    session_id: str | None
    profile: RunProfile
    accepted_at: datetime
    state: Literal["CREATED"] = "CREATED"
    api_version: str = "0.1"


@dataclass(frozen=True)
class RunSnapshot:
    run_id: str
    session_id: str | None
    state: str
    reason_code: str | None
    last_sequence: int
    pending_approval_ids: tuple[str, ...]
    unresolved_attempt_ids: tuple[str, ...]
    started_at: datetime
    updated_at: datetime
    finished_at: datetime | None


@dataclass(frozen=True)
class CommandReceipt:
    run_id: str
    request_id: str


@dataclass(frozen=True)
class SteeringInput:
    guidance: str


@dataclass(frozen=True)
class CancelResult:
    status: Literal["requested", "already_terminal", "not_found"]


class SubscriptionFrame(Protocol):
    """Marker contract for the typed subscription frame union."""


class AgentRuntime(Protocol):
    async def start(self, input: RunInput) -> RunReceipt: ...

    async def get_run(self, run_id: str, *, principal: Principal) -> RunSnapshot: ...

    def subscribe(
        self, run_id: str, *, principal: Principal, after_sequence: int = 0
    ) -> AsyncIterator[SubscriptionFrame]: ...

    async def steer(
        self, run_id: str, guidance: SteeringInput, *, principal: Principal
    ) -> CommandReceipt: ...

    async def cancel(
        self, run_id: str, *, principal: Principal, request_id: str
    ) -> CancelResult: ...

    async def resume(
        self, run_id: str, *, principal: Principal, request_id: str
    ) -> CommandReceipt: ...


class _CoreAgentRuntime:
    def __init__(
        self, config: HarnessConfig, effective_config: EffectiveConfig, policy_engine: PolicyEngine
    ) -> None:
        self.config = config
        self.effective_config = effective_config
        self.policy_engine = policy_engine

    async def start(self, input: RunInput) -> RunReceipt:
        raise UnsupportedOperationError("run execution is outside the S0 contract")

    async def get_run(self, run_id: str, *, principal: Principal) -> RunSnapshot:
        raise UnsupportedOperationError("run queries are outside the S0 contract")

    def subscribe(
        self, run_id: str, *, principal: Principal, after_sequence: int = 0
    ) -> AsyncIterator[SubscriptionFrame]:
        raise UnsupportedOperationError("subscriptions are outside the S0 contract")

    async def steer(
        self, run_id: str, guidance: SteeringInput, *, principal: Principal
    ) -> CommandReceipt:
        raise UnsupportedOperationError("run control is outside the S0 contract")

    async def cancel(
        self, run_id: str, *, principal: Principal, request_id: str
    ) -> CancelResult:
        raise UnsupportedOperationError("run control is outside the S0 contract")

    async def resume(
        self, run_id: str, *, principal: Principal, request_id: str
    ) -> CommandReceipt:
        raise ResumeUnsupported("ephemeral runs cannot be resumed")


def make_runtime(config: HarnessConfig) -> AgentRuntime:
    """Construct a core runtime without optional packages or external effects."""
    if not isinstance(config, HarnessConfig):
        raise TypeError("config must be a HarnessConfig")
    effective_config = build_effective_config(config)
    policy = config.policy_engine if config.policy_engine is not None else DenyAllPolicy()
    return _CoreAgentRuntime(config, effective_config, policy)
