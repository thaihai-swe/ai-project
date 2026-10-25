# Public API and Stable Contracts

**Document ID:** DOC-006  
**Version:** 0.2.0  
**Status:** Draft for review — not approved  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Stability taxonomy

`Public` APIs are exported from documented package roots and covered by version policy. `Experimental` surfaces require explicit opt-in; `Internal` classes under private modules are not compatibility commitments. All typed result structures include a schema version.

## 2. Core API sketch

```python
from dataclasses import dataclass
from typing import AsyncIterator, Protocol

@dataclass(frozen=True)
class RunInput:
    session_id: str | None
    user_content: str

class ModelProvider(Protocol):
    async def stream(self, request: "ModelRequest") -> AsyncIterator["ModelDelta"]: ...

class Tool(Protocol):
    @property
    def descriptor(self) -> "ToolDescriptor": ...
    async def execute(self, arguments: object, context: "ToolContext") -> "ToolResult": ...

class ContextBuilder(Protocol):
    async def build(self, state: "RunState") -> "ModelRequest": ...

class PolicyEngine(Protocol):
    async def authorize(self, intent: "ToolIntent", context: "ToolContext") -> "PolicyDecision": ...

class AgentRuntime(Protocol):
    def run(self, input: RunInput) -> AsyncIterator["AgentEvent"]: ...
    async def cancel(self, run_id: str) -> None: ...
```
These are proposed signatures; `RunState`, schema objects and exact cancellation API require an implementation ADR.

## 3. Run and tool context

`ToolContext` contains immutable run/session IDs, principal identity, scoped capabilities, cancellation handle, artifact access, and explicitly injected service interfaces. The underlying provider model text receives only material intentionally placed into the model request, not raw principal tokens.

## 4. Provider capability negotiation

Adapters declare structured tool calls, JSON constraints, parallel tool calls, multimodal inputs, prompt caching, reasoning/thinking fields and token accounting with capability descriptors. The runtime must either implement an explicit fallback or return an unsupported-capability error.

## 5. Tool contract and error taxonomy

Validation errors are distinct from permission denials, timeouts, cancellation, transport failure, application failure and ambiguous side effects. A rejected tool argument is never silently rewritten to a materially different request; narrowly defined JSON normalization may be enabled per tool with audit capture.

## 6. Events

Every event includes `event_id`, `run_id`, `sequence`, `timestamp`, `type`, `payload`, `schema_version`, and correlation identifiers. Events are append-only and strictly ordered *per run*; delivery to remote subscribers may be at least once, so clients deduplicate by event ID.

## 7. Compatibility gates

Snapshot schema exports, adapter conformance tests, minimal application imports and sample consumer tests run on every change. Binary or transport compatibility is not inferred from Python type hints alone.

## 8. Baseline v0.2.0 public contract proposal

The signatures below are *design sketches* and not verified Python implementation. Defaults use ephemeral execution and restrictive authorization, never implicit unrestricted execution.

```python
from dataclasses import dataclass, field
from enum import Enum
from typing import AsyncIterator, Literal, Protocol

class RunProfile(str, Enum):
    EPHEMERAL = "ephemeral"
    DURABLE = "durable"

@dataclass(frozen=True)
class Principal:
    subject: str
    tenant_id: str
    scopes: frozenset[str] = frozenset()

@dataclass(frozen=True)
class RunPolicy:
    max_model_steps: int = 24
    max_tool_calls: int = 100
    timeout_seconds: float = 600.0
    approval_timeout_seconds: float = 300.0

@dataclass(frozen=True)
class AgentConfig:
    provider: "ModelProvider"
    tools: "ToolRegistry"
    context_builder: "ContextBuilder"
    policy: "PolicyEngine"
    run_policy: RunPolicy = field(default_factory=RunPolicy)
    profile: RunProfile = RunProfile.EPHEMERAL
    journal: "RunJournal | None" = None
    # Construction MUST reject a DURABLE profile with journal=None.

@dataclass(frozen=True)
class RunInput:
    principal: Principal             # Trusted host supplies this; never LLM.
    user_content: str
    session_id: str | None = None
    required_capabilities: frozenset[str] = frozenset()

@dataclass(frozen=True)
class CancelResult:
    run_id: str
    disposition: Literal["requested", "already_terminal", "not_found"]

class AgentRuntime(Protocol):
    def run(self, input: RunInput) -> AsyncIterator["AgentEvent"]: ...
    def resume(self, run_id: str, principal: Principal, *, after_sequence: int = 0) -> AsyncIterator["AgentEvent"]: ...
    async def cancel(self, run_id: str) -> CancelResult: ...
```

A stream-returning `run` is the minimum SDK API. An optional `RunHandle` can compose subscribe/stop/status functions, but does not redefine core semantics. `resume` MUST fail with `ResumeUnsupported` for ephemeral runs and `AccessDenied` for unauthorized identities. API callers MUST NOT infer tool completion solely from a disconnected stream.

### Typed complementary contracts

`ToolDescriptor` includes stable tool ID/version, JSON input schema, effect (`PURE | READ_EXTERNAL | LOCAL_WRITE | EXTERNAL_WRITE | UNKNOWN`), required scopes, resource resolution policy, concurrency key policy, and idempotency strategy (`IDEMPOTENT | KEYED | RECONCILABLE | UNSAFE`). `ToolContext` is immutable and contains trusted principal, run/session ID, cancellation, policy grant, injected scoped services and an audit correlation ID. Tool-supplied argument fields never override context identity.

`ModelProvider.capabilities()` returns versioned named capabilities such as `tool_calls`, `parallel_tool_calls`, `json_schema`, `vision`, `reasoning`, `prompt_cache`, each with support level and limits. A required unsupported feature raises `UnsupportedCapability` before dispatch. Optional fallback is allowed only when the caller explicitly enables it, and the fallback is reported in an event.

`AgentEvent` requires `schema_version`, `event_id`, `run_id`, `sequence`, `timestamp`, `type`, `payload` and correlation metadata. Sequence numbers strictly increase per run. Durable replay is at-least-once and must deduplicate by event ID. Public event consumers should ignore unknown optional payload fields and reject incompatible schema majors. Cancellation request is not a completed cancellation; only a terminal `run_finished(status="cancelled")` represents terminal cancellation.

### Errors and lifecycle rules

Typed public failures: `ConfigError`, `ValidationFailure`, `AccessDenied`, `ApprovalExpired`, `ResumeUnsupported`, `UnsupportedCapability`, `ToolTimeout`, `EffectUncertain`, `ProviderUnavailable`, `RunAlreadyTerminal`. A tool failure normally yields a structured tool result, unless the runtime cannot preserve state integrity. The runtime must always attempt a single authoritative terminal/suspended status and persist it for durable runs before publishing success claims.

## Source lineage and claim classification

- **Legacy source-derived:** The three files in `docs/legacy/` document the original pure-Python coroutine loop, provider separation, tool contracts, permissions, context pruning, persistence and planned domain applications. They remain preserved verbatim.
- **Proposed redesign:** Three-layer/three-package boundaries, refined durable execution, tenant-aware policy, provenance and capability composition are architectural recommendations pending explicit approval.
- **Not verified:** Repository source, test output, referenced prior implementation plan and the nineteen ADR files were not supplied. Statements about production readiness, actual completed features and performance are not independently validated.
- **External inspiration:** Pi's small agent core and Google Research Harness²'s evaluation/improvement ideas inform the direction, but exact third-party feature compatibility is not asserted here.

## Review and approval checklist

- [ ] Product owner confirms scope and terminology.
- [ ] Security reviewer checks privileges, data handling and failure modes where relevant.
- [ ] API owner checks consistency with DOC-006 and other cross-references.
- [ ] Engineering owner supplies tests or implementation evidence for claims of completion.
- [ ] Document status changed to Approved only after explicit review.


## Kernel boundary reconciliation note (review pending)

The companion [`KERNEL_ARCHITECTURE_AND_BOUNDARIES.md`](KERNEL_ARCHITECTURE_AND_BOUNDARIES.md) records core-owned versus injected capabilities and unresolved `RunHandle`, approval/replay and authorization questions. DOC-006 continues to own precise API signatures; the supplement must not be interpreted as a finalized API.
