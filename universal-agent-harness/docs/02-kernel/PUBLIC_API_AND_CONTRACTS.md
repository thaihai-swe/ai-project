# DOC-006 — Public API and Stable Contracts

**Document ID:** DOC-006  
**Design version:** 0.5.0-design-candidate  
**Status:** Design-complete for cross-document review; **not formally approved or implemented**  
**Date:** 2026-10-25  
**Authority:** Public SDK interfaces, type contracts, error categories and event wire schema.  
**Normative dependencies:** DOC-005 v0.4.0 (lifecycle), kernel boundary supplement v0.3.0, DOC-007 (durability), DOC-010 (tool effects), DOC-011 (security).  

> This specification proposes API contracts. Python fragments are **illustrative interface declarations, not runnable software**. Legacy behavior and completion claims are preserved in `docs/legacy/` but have not been source-verified. No implementation work is authorized by this document.

## 1. Goals and design authority

- Define a **small, stable, asynchronous, model-agnostic** host API suitable for RAG, coding, DevOps and business workflows.
- Preserve DOC-005's 13 states verbatim: `CREATED`, `PREPARING`, `MODEL_STREAMING`, `TOOL_PREFLIGHT`, `WAITING_APPROVAL`, `EXECUTING`, `CHECKPOINTING`, `RECOVERING`, `CANCELLING`, `SUSPENDED`, `COMPLETED`, `CANCELLED`, `FAILED`.
- Separate **commands**, **read-only queries**, **event subscriptions**, and **host-controlled decisions**; a subscriber is not the owner of an execution.
- Keep optional services outside the kernel; kernel calls injected interfaces and owns enforcement and lifecycle decisions.
- Make durability, authorization, streaming, versioning and provider degradations explicit; never infer success from a stream ending.

**Precedence:** DOC-005 controls legal state transitions; DOC-006 controls public names and parameter shapes; DOC-007 controls transactional persistence; DOC-010 controls effect and idempotency rules; DOC-011 controls authorization evaluation. Unresolved incompatibility is a design blocker, not a choice to silently override another document.

## 2. Surface and compatibility classification

| Tier | Promise | Examples |
|---|---|---|
| **Stable Public** | Documented semantic compatibility within major API version | `AgentRuntime`, `RunInput`, `RunReceipt`, event envelope, error codes, extension protocols |
| **Experimental** | Explicit feature flag and no stable compatibility promise | automated configuration optimization, exotic replay subscribers |
| **Internal** | No consumer compatibility guarantee | state reducers, scheduling implementation, provider framing parsers |

Python semantic API version and serialized event `schema_version` are **separate**. Public schemas have stable discriminators and well-defined optional fields. Internal model wire formats are not public event formats.

## 3. Canonical identities and immutable configuration

**Identifiers:** `run_id` uniquely names a single run; `session_id` groups history; `model_step_id` identifies one provider attempt; `tool_call_id` identifies a model proposal; `tool_attempt_id` names one dispatch attempt; `event_id` uniquely names a committed event. IDs are opaque. `correlation_id` and `causation_id` provide tracing, not authorization.

**Trusted host supplied:** `Principal(subject, tenant_id, scopes, attributes)`, policy configuration, service bindings, run execution mode, and application identity. No model-generated argument or retrieved content can overwrite trusted fields.

**Configuration is frozen per run:** Effective provider, registered tool descriptors, authorization policy reference, context strategy, limits and run execution mode are snapshotted or version-pinned on start. Any supported hot-reload affects future runs unless a controlled migration is approved.

```python
# Interface sketch only — Python-like notation, not implementation.
class RunProfile(Enum):
    EPHEMERAL = "ephemeral"
    DURABLE = "durable"

@dataclass(frozen=True)
class Principal:
    subject: str
    tenant_id: str
    scopes: frozenset[str]
    attributes: Mapping[str, str]  # trusted host claims; no secrets exposed to model

@dataclass(frozen=True)
class RunPolicy:
    max_model_steps: int = 24
    max_tool_calls: int = 100
    timeout_seconds: float = 600.0
    approval_timeout_seconds: float = 300.0
    max_input_tokens: int | None = None
    max_output_tokens: int | None = None
    max_cost: Decimal | None = None
    disconnect_behavior: Literal["continue", "cancel_on_owner_disconnect"] = "continue"

@dataclass(frozen=True)
class HarnessConfig:
    provider: ModelProvider
    tools: ToolRegistry
    context_builder: ContextBuilder
    policy_engine: PolicyEngine        # mandatory; never silently omitted
    run_policy: RunPolicy
    profile: RunProfile = RunProfile.EPHEMERAL
    journal: RunJournal | None = None  # mandatory for DURABLE
    execution_services: ServiceRegistry | None = None
```

**Validation:** Invalid limits, missing policy, duplicate tool IDs, incompatible provider capabilities, or `DURABLE` without a compatible journal fail at construction or start **before an effect is dispatched**. `EPHEMERAL` permits in-process streaming but no crash recovery guarantee. A deny-all policy is a valid explicit policy.

## 4. Execution API: command/query/subscription separation

We select an **explicit start command returning a receipt**, plus subscription and snapshot reads. This replaces the earlier ambiguous `run() -> AsyncIterator` as the **canonical API**; an optional `run_stream()` convenience may wrap these but may not change semantics.

```python
class AgentRuntime(Protocol):
    async def start(self, input: RunInput) -> RunReceipt: ...
    async def get_run(self, run_id: str, *, principal: Principal) -> RunSnapshot: ...
    def subscribe(self, run_id: str, *, principal: Principal,
                  after_sequence: int = 0) -> AsyncIterator[SubscriptionFrame]: ...
    async def steer(self, run_id: str, guidance: SteeringInput,
                    *, principal: Principal) -> CommandReceipt: ...
    async def cancel(self, run_id: str, *, principal: Principal,
                     request_id: str) -> CancelResult: ...
    async def resume(self, run_id: str, *, principal: Principal,
                     request_id: str) -> CommandReceipt: ...
    async def resolve_approval(self, run_id: str, approval_id: str,
                               decision: ApprovalResolution,
                               *, principal: Principal) -> CommandReceipt: ...
```

| API | Semantics | Idempotency / failure |
|---|---|---|
| `start` | Validates config & trusted principal, allocates run, returns durable/ephemeral receipt after run creation accepted | Caller `request_id` recommended for durable deduplication; no tool effect before persistence prerequisite |
| `get_run` | Snapshot of authoritative status, reason, last event sequence and pending work | Subject to tenant and run access checks |
| `subscribe` | Observe events without acquiring run ownership | Durable replay after cursor; ephemeral only available retained in-memory history; cursor gaps explicit |
| `steer` | Queue authenticated guidance for next model request boundary | Durable receipt only after journaled; rejected for terminal runs |
| `cancel` | Request cancellation, closes new dispatch gate | `requested` does not mean `CANCELLED`; repeated `request_id` deduped |
| `resume` | Durable only: request fenced recovery from `SUSPENDED` | `ResumeUnsupported` for ephemeral; `RunNotSuspended` when invalid; fencing prevents two owners |
| `resolve_approval` | Resolve exact pending approval with authorized principal and scope | Bound to approval/version/digest; reject expired, already resolved, or mismatched |

**Design decision:** The previous `resume(run_id, after_sequence)` conflated **execution resume** and **event replay**. They are now separate operations. `subscribe(after_sequence)` replays observations; `resume(request_id)` restarts a safely suspended computation. A terminated run is never restarted in place; start a new run if necessary. `RunHandle` may be a thin convenience, not an alternate state owner.

### Runtime composition (normative public factory contract)

`make_runtime(config: HarnessConfig) -> AgentRuntime` is the sole canonical composition factory. The factory validates the supplied trusted provider, tool registry, context builder, policy engine, limits, optional journal and adapters; resolves any enabled optional capabilities into an immutable `EffectiveConfig`; and returns an `AgentRuntime` bound to those injected implementations. Invalid configurations raise a typed `ConfigurationError` **before** accepting a run. The factory does not create a principal, issue permission grants, download plugins implicitly or call a model. Run identity is provided on every `RunInput` by the authenticated host. The optional `AgentRuntime(...)` concrete class constructor is an internal implementation detail; do not document an independent conflicting public constructor. Runtime creation is synchronous and performs no asynchronous network activation; asynchronous plugin setup, if needed, is an explicit operation before factory completion.

```python
# Normative interface shape; pseudocode, not a shipped implementation.
def make_runtime(config: HarnessConfig) -> AgentRuntime: ...
```

### Subscription frames (normative public discriminated union)

`subscribe()` yields a `SubscriptionFrame` union, **never a bare `AgentEvent`**. Variants have mutually exclusive `kind` discriminators:

- `EventFrame(kind="event", event: AgentEvent)` contains a committed authoritative event with a monotonically increasing per-run sequence. In durable mode events replay with stable `event_id` and `sequence`.
- `GapFrame(kind="gap", requested_after: int, earliest_available_sequence: int, snapshot_sequence: int)` reports missing retained events. It has no event ID or authoritative sequence. On receiving a gap, the subscriber must obtain an authorized snapshot and resubscribe from an available cursor; the stream does not silently continue beyond the gap.
- `SupplementFrame(kind="supplement", supplement_type: str, payload: SafePayload)` is an unsequenced, live-only observation, e.g. text delta or tool progress; it is neither journaled nor replayable and cannot be used as execution proof.

For the initial baseline, model deltas and progress are live-only supplements, **not** durable `AgentEvent` entries. A deployment may optionally record a summary as a distinct, versioned authoritative event, but may not assign journal sequence numbers to ephemeral frames. All state transitions, effect outcomes, approvals and terminal facts needed for durable recovery remain authoritative events. A subscription whose requested cursor is greater than the last committed sequence fails with typed `InvalidCursor`; a cursor below the retention floor receives `GapFrame` first. Backpressure closes the subscription with a typed cursor-recovery signal rather than silently dropping authoritative events. Subscriber authorization and redaction follow DOC-011.

## 5. Inputs and receipts

```python
@dataclass(frozen=True)
class RunInput:
    principal: Principal
    user_content: ContentParts       # text in v1 baseline; extensible typed parts
    session_id: str | None = None
    required_capabilities: frozenset[str] = frozenset()
    request_id: str | None = None
    metadata: Mapping[str, SafeScalar] = field(default_factory=dict)

@dataclass(frozen=True)
class RunReceipt:
    run_id: str
    session_id: str | None
    profile: RunProfile
    accepted_at: datetime
    state: Literal["CREATED"]
    api_version: str

@dataclass(frozen=True)
class RunSnapshot:
    run_id: str
    session_id: str | None
    state: RunStateName
    reason_code: RunReason | None
    last_sequence: int
    pending_approval_ids: tuple[str, ...]
    unresolved_attempt_ids: tuple[str, ...]
    started_at: datetime
    updated_at: datetime
    finished_at: datetime | None
```

Content is a bounded, typed sequence (e.g., text and future media references) with explicit trust/provenance, never arbitrary executable Python objects. `metadata` is allowlisted, size-bounded and not a place to pass credentials. Snapshot's pending identifiers are visibility-filtered. Error delivery for rejected `start` is a typed error; a run that was created and subsequently fails has a recorded `FAILED` state.

## 6. Lifecycle, cancellation and finish contract

The thirteen states and guards are **exactly DOC-005's**. Public state is read-only. `CANCELLING` is an active state, `SUSPENDED` is nonterminal and recoverable (durable only), and `COMPLETED | CANCELLED | FAILED` are terminal. A model refusal may still complete normally with a refusal content block; refusing a user's request is not necessarily a runtime error.

**Terminal invariant:** There is exactly one authoritative persisted `run_finished` per terminal durable run; repeated delivery does not imply multiple terminal transitions. All effect attempts are settled or explicitly listed as unresolved in `FAILED`/`SUSPENDED`. Cancellation cannot promise rollback; `cancel()` returns `requested | already_terminal | not_found` (with `not_found` not leaking cross-tenant run existence).

**Ephemeral suspension:** Ephemeral runs do not enter durable `SUSPENDED`; a process loss destroys recovery capability. A live approval wait uses `WAITING_APPROVAL` without cross-process resumption.

**Limits:** Model/tool/time/token/cost limit exhaustion cannot produce `COMPLETED`; DOC-005 determines `FAILED` vs explicitly configured durable `SUSPENDED`, with reason code retained. Tool failures are normally structured tool outcomes, while run-integrity failures are run errors.

## 7. Provider and content contracts

```python
class ModelProvider(Protocol):
    def capabilities(self) -> ProviderCapabilities: ...
    def stream(self, request: ModelRequest,
               *, cancellation: CancellationToken) -> AsyncIterator[ModelDelta]: ...

class ContextBuilder(Protocol):
    async def build(self, context: ContextRequest) -> ModelRequest: ...
```

Provider capabilities are **versioned and explicit**: `tool_calls`, `parallel_tool_calls`, `json_schema`, `vision`, `reasoning`, `prompt_cache`, `usage_reporting`, plus limits per feature. `ModelRequest` contains canonical content parts, tool declarations and generation options; provider adapters own wire transformations. `ModelDelta` is a discriminated union: `text_delta`, `content_part_delta`, `tool_call_fragment`, `usage_delta`, `response_finished`, `provider_error`. The kernel MUST assemble tool call fragments to completion before `TOOL_PREFLIGHT`; incomplete fragments never execute.

Required unsupported capability -> `UnsupportedCapability` before model dispatch. Optional fallback is **opt-in**, policy-compatible and emitted as a `capability_fallback` event; a provider adapter may not silently discard system/tool semantics. Retries must preserve request/attempt identities and provider errors are not conflated with tool errors.

`ContextRequest` carries run and step IDs, bounded authorized history, trust labels, budget, tool loadout and context strategy, with read-only service access. A context builder cannot modify principal, policy grants, or durable journal records. Tool/model content remains untrusted evidence unless a trusted host promotes it through a controlled process.

## 8. Tool registration and execution contracts

```python
class Tool(Protocol):
    @property
    def descriptor(self) -> ToolDescriptor: ...
    async def execute(self, arguments: ValidatedArguments,
                      context: ToolContext) -> ToolResult: ...

class ToolRegistry(Protocol):
    def resolve(self, tool_id: str, version: str) -> Tool | None: ...
    def list_descriptors(self) -> Sequence[ToolDescriptor]: ...

class PolicyEngine(Protocol):
    async def authorize(self, intent: ToolIntent,
                        context: AuthorizationContext) -> PolicyDecision: ...
```

**ToolDescriptor (required):** stable `tool_id`, `version`, schema version + strict JSON input schema, output schema or media type, effect `PURE | READ_EXTERNAL | LOCAL_WRITE | EXTERNAL_WRITE | UNKNOWN`, required scopes, resource resolver, concurrency key policy, idempotency strategy `IDEMPOTENT | KEYED | RECONCILABLE | UNSAFE`, and timeout/limit hints. Tool ID names may not spoof reserved kernel commands.

**ToolContext (required):** immutable authenticated principal, run/session/step/call/attempt IDs, validated arguments, cancellation token, scoped service references, policy grant token/reference, attempt deadline, correlation IDs. Services are the subset explicitly granted by the host; tools cannot replace `Principal` or self-assert approval. Tool results have `status = SUCCESS | ERROR | CANCELLED | TIMEOUT | UNCERTAIN`, bounded preview + artifact references + classified provenance. An external effect with unknown commit outcome MUST be `UNCERTAIN`, not `ERROR` eligible for blind retry.

**Tool scheduling:** Kernel calls the policy gate after strict argument validation and resource resolution and **again** where grant validity requires checking; executor adapters enforce isolation. Concurrency is driven by effect/resource conflicts and committed grants, not simply by a `read`/`write` name. Only authorized attempts may dispatch, and durable effectful attempts have journaled intent before dispatch (DOC-007/010). Tool-specific idempotency is declared but actual external guarantees require adapter evidence.

## 9. Authorization and approval contracts

`PolicyDecision` is a discriminated union: `ALLOW(grant, policy_version, expires_at)`, `DENY(code, explanation_for_caller)`, `REQUIRE_APPROVAL(approval_request)`. Policy engine outage, unknown effect or unresolved resource -> **fail closed**, never implicitly allow. `plan/default/auto` are caller-level usability policies that cannot expand principal scopes. Tool hooks and plugins may only impose more restrictions than the authorization boundary, never lift denials.

`ApprovalRequest` binds immutable `approval_id`, `run_id`, `tool_call_id`, canonical intent digest, target resource, effect class, trusted subject/tenant, policy version and deadline. `ApprovalResolution` includes approver principal, decision and one-time resolution `request_id`. Approval is invalid after expiry, digest mismatch, policy change or scope change; reevaluate policy before execution. Durable parked approval requires a persisted record and may reauthorize on resume; no executable grant is inferred from presence of a model-generated approval string.

## 10. Events: canonical public naming and envelope

**Design choice:** adopt `snake_case` semantic event names from DOC-005, instead of prior dotted `tool.intent_recorded` examples. Internal journal record kinds may be finer grained, but public consumers must not depend on them. The transition from a previous draft's dotted event namespace is **not a compatibility break** because v0.2.0 never became approved/public.

```json
{
  "schema_version": "1.0",
  "event_id": "evt_opaque",
  "run_id": "run_opaque",
  "session_id": "ses_opaque",
  "sequence": 17,
  "timestamp": "2026-10-25T00:00:00Z",
  "type": "tool_finished",
  "correlation_id": "opaque",
  "causation_id": "evt_previous",
  "payload": {"tool_call_id": "call_opaque", "tool_attempt_id": "attempt_opaque", "status": "SUCCESS", "result_ref": "artifact_opaque"}
}
```

**Required envelope:** `schema_version` (major.minor), `event_id`, `run_id`, `sequence` (strict monotonic per run), `timestamp` (UTC), `type` and typed `payload`. `session_id`, `correlation_id`, `causation_id` are nullable. Durable events are committed before delivery; replay is at least once; consumers deduplicate by `event_id`. Ordering is per-run only. Unknown payload optional fields may be ignored within same major; unknown major MUST be rejected unless consumer explicitly negotiates compatibility. Event data is redacted according to caller permissions.

**Canonical public event registry (v1 candidate):**

| Event type | Minimal fields | Constraint |
|---|---|---|
| `run_started` | `profile`, `policy_ref` | One accepted run creation |
| `run_state_changed` | `from`, `to`, `reason_code?` | Must represent legal DOC-005 transition; internal state events may be coalesced only if authoritative state reconstructible |
| `model_step_started` | `model_step_id`, `provider_capability_ref` | Each model attempt |
| `model_delta` (reserved, not emitted as authoritative in v1) | `model_step_id`, `content_kind`, `delta` | v1 streaming uses unsequenced `SupplementFrame`; do not persist a fictitious event |
| `model_step_finished` | `model_step_id`, `stop_reason`, `usage?` | No runnable partial tool arguments |
| `tool_preflight` | `tool_call_id`, `tool_id`, `decision_class` | No raw secrets |
| `approval_requested` | `approval_id`, `deadline`, `safe_summary` | Tied to exact canonical intent |
| `approval_resolved` | `approval_id`, `decision`, `resolution_reason` | No grant reuse |
| `tool_started` | `tool_call_id`, `tool_attempt_id`, `tool_id` | Only after grants and durable intent journal |
| `tool_progress` (reserved, not emitted as authoritative in v1) | `tool_attempt_id`, `preview_ref` | v1 uses unsequenced `SupplementFrame` |
| `tool_finished` | `tool_attempt_id`, `status`, `result_ref?` | `UNCERTAIN` distinct from ERROR |
| `checkpoint_committed` | `checkpoint_ref`, `last_sequence` | Durable only |
| `run_suspended` | `reason_code`, `resume_prerequisites` | Nonterminal durable |
| `run_resumed` | `recovery_epoch`, `fencing_ref` | After authorized lease acquisition |
| `run_finished` | `final_state`, `reason_code`, `unresolved_attempt_ids` | Exactly one authoritative terminal record |
| `capability_fallback` | `capability`, `strategy` | Only after opt-in and safe fallback |
| `stream_gap` | `requested_after`, `earliest_available` | Stream control signal; not a persisted lifecycle event |

**Event-contract distinction:** `stream_gap` is a `GapFrame`, not an authoritative `AgentEvent`; `model_delta` and `tool_progress` are live-only `SupplementFrame` observations in v1. DOC-007 owns retention/recovery. Only persisted events consume authoritative per-run sequence numbers.

## 11. Subscriber behavior and event retention

`after_sequence=0` requests all available events. Positive cursors request events with `sequence > after_sequence`. For a durable journal, if the sequence is outside retention, subscription yields a `GapFrame` and caller uses `get_run()` plus a fresh available cursor; no silent skip. Stream termination (subscriber cancellation, network failure, server restart) does **not** imply `CANCELLED` or `FAILED`. Subscriptions must respect tenant authorizations and redact payloads. Bounded buffering/backpressure is required; overflow follows explicit gap/disconnect policy, never unbounded buffering.

## 12. Public errors, outcomes and idempotency

All public errors have stable `code`, `message`, `retryable`, `run_id?`, `correlation_id?`, and policy-safe details. No exception message should leak tenant existence, secrets or full tool arguments.

| Public error | Typical trigger | Recovery behavior |
|---|---|---|
| `ConfigError` | invalid config / missing durable journal | Correct configuration; no run dispatched |
| `ValidationFailure` | invalid user or tool input | Correct/retry input, not unauthorized auto-healing |
| `AccessDenied` | unauthorized run, resource or command | Do not reveal cross-tenant existence |
| `PolicyUnavailable` | missing/unresponsive mandatory policy decision | Fail closed, bounded retry only before effects |
| `ApprovalExpired` | stale scoped approval | Reauthorize if policy permits |
| `ResumeUnsupported` | ephemeral run recovery attempted | Start new run |
| `RunNotSuspended` | resume issued in non-suspended state | Inspect snapshot |
| `UnsupportedCapability` | required provider feature missing | Choose provider or explicit fallback |
| `ToolTimeout` | bounded tool execution elapsed | Inspect effect status before retry |
| `EffectUncertain` | external outcome cannot be proven | Suspend/reconcile; never blindly replay |
| `ProviderUnavailable` | model transport or provider failure | Retry only within model budget |
| `RunAlreadyTerminal` | command on terminal run | Start new run / inspect |
| `CursorExpired` | event replay cursor outside retention | Use snapshot and current cursor |
| `LeaseConflict` | concurrent durable resume ownership | Retry after handoff; no parallel dispatch |
| `JournalUnavailable` | cannot atomically journal required durable state | No effectful dispatch; fail/suspend safely |

`cancel()` returns a receipt `requested | already_terminal | not_found` and never promises immediate stop. Repeated same `request_id` must produce equivalent command outcome where a durable idempotency store is available. `resolve_approval` and `resume` similarly require command IDs for durable deduplication.

## 13. Extension and provider compliance

Adapters implement **ports**, not kernel subclasses: Provider, ContextBuilder, Tool, ToolRegistry, PolicyEngine, Journal, ApprovalBroker, ArtifactStore, ExecutionBackend. Adapter conformance suites test schema negotiation, authorization, cancellation, tenant scoping, stream gaps, fenced resumption and error classification. The core must not import extension package modules. `agent-harness-evals` can import both to execute contract tests but has no production authorization power. Plugin descriptors are immutable/versioned per run, and hot unload cannot revoke an already dispatched external side effect.

## 14. API security and privacy invariants

1. No `Principal` or tenant identity is inferred from model content.
2. Access control applies to start, snapshots, subscriptions, steering, cancellation, resume and approval; not just tool calls.
3. Every effectful tool execution must pass the mandatory gate; no bypass via hooks, alternate runners or dynamic MCP mounts.
4. A read operation may still require sensitive data authorization.
5. No private credentials, raw tool arguments or unredacted external content in default public telemetry.
6. Durable effect attempt records are append-only / auditable and are committed before execution where mandated.
7. Denied or unsupported operations are not silently softened to success.
8. Only a trusted host may construct/inject services and trusted identity context.

## 15. Acceptance scenarios (design gates; not yet executed)

| ID | Scenario | Passing contract |
|---|---|---|
| API-01 | Minimal RAG app initializes without coding tools | No Git/bash/container dependencies required |
| API-02 | Durable start without journal | `ConfigError`, no dispatch |
| API-03 | Missing policy | `ConfigError` or fail-closed policy; never allow |
| API-04 | Provider lacks required tool calls | `UnsupportedCapability` before model call |
| API-05 | Incomplete streamed tool JSON | No preflight/execution |
| API-06 | Invalid/forged principal in user content | Trusted principal unchanged |
| API-07 | Two subscriptions on one run | Independent observers; no double execution |
| API-08 | Subscription disconnect | Does not inherently cancel run |
| API-09 | Durable replay duplicate | Same `event_id`, deduplicated correctly |
| API-10 | Resume vs subscribe | Only `resume` may acquire execution lease |
| API-11 | Unauthorized resume or event access | Access denied without tenant existence disclosure |
| API-12 | Concurrent resumes | Single fenced owner; `LeaseConflict` |
| API-13 | Approval grant digest changed | Rejected; no dispatch |
| API-14 | Cancel + complete race | One terminal authoritative record |
| API-15 | External operation times out ambiguously | `UNCERTAIN`, no blind retry |
| API-16 | Model/tool events contain secrets | Public payload redacted by policy |
| API-17 | Cursor out of retention | `stream_gap` / `CursorExpired`, no silent gap |
| API-18 | Unknown event major | Explicit incompatibility response |
| API-19 | Resource conflict among tools | Effect-aware scheduling enforced |
| API-20 | Ephemeral execution resume | `ResumeUnsupported` |
| API-21 | Cost/time/model-step exhaustion | Non-success status and precise reason |
| API-22 | Tool hook attempts to raise permissions | Kernel blocks dispatch |

## Additional operational invariants

| Document | DOC-006 resolution | Required follow-on owner action |
|---|---|---|
| DOC-005 | Exact 13 states preserved; resume and subscription separated | No lifecycle state changes required |
| DOC-007 | Public event names snake_case; replay cursor, snapshot and journal ownership clarified | Specify authoritative journal record types, retention and stream-gap storage handling |
| DOC-010 | Public descriptor/effect/status contracts standardized | Bind attempt-state taxonomy and reauthorization concurrency keys |
| DOC-011 | Access on all control/query APIs and scoped approvals specified | Define approver delegation/revocation and policy decision expiry |
| DOC-003 | Contracts inward; extension implementations injected | Update topology illustrations at next architecture freeze |
| DOC-002 | Stable SDK and negative/positive acceptance coverage added | Map API-01..22 to PRD requirement IDs |
| DOC-009 | Plugin registration/versioning per run scoped | Define installation/trust distribution manifest later |
| DOC-020 | Public compatibility tiers and event schema major/minor | Formalize deprecation window and compatibility matrix |

- `subscribe(run_id, cursor)` proposes a stream of `EventFrame | CursorGapFrame | HeartbeatFrame`. A cursor gap contains oldest retained and latest committed positions and a snapshot recovery reference. It is not a state-machine transition. This replaces the previously undecided exception-versus-frame alternative if approved.
- `resume(run_id, ...)` is exclusively a command to restart eligible suspended durable execution, not to reconnect observers.
- Events are scoped to authenticated principal/tenant; reconnect and replay require reauthorization.
- Canonical `AgentMessage` and `MessageBlock` discriminators are versioned, but their complete public field list remains pending a dedicated schema sign-off.
- All return types and event names defined earlier remain authoritative unless this pending proposal is approved and normatively incorporated.

## Configuration and capability public contracts

Public contracts include immutable `EffectiveConfig`, `ConfigProvenance`, `CapabilityDescriptor`, `CapabilityConfig`, `ConfigResolutionReport`, and run-bound `EffectiveConfigRef`. Optional feature selection uses `inherit | enabled | disabled` (inherit is only valid where an explicit parent setting exists). The kernel accepts only validated effective configuration; it does not fetch profile data from extension storage directly.

Each resolved configuration includes: configuration schema version and digest, capability/version pins, model/provider requirements, prompt references and digests, resource budgets, authorized scopes, redacted provenance, schema version and deterministic digest. Unknown fields fail validation, with intentional extension points explicitly namespaced. Values representing secrets are scoped references, not plaintext.

`AgentRuntime.start()` binds a configuration snapshot. `get_run()` exposes safe references to it; `resume()` checks pinned version compatibility and never replaces it silently. Subscriptions and events must redact secret-bearing fields. Capability configuration never bypasses per-call authorization.


## Canonical direct-configuration SDK boundary

`HarnessConfig` is the developer-supplied configuration contract. `EffectiveConfig` is the immutable, validated, redacted, run-bound result. `RunProfile` above refers **only** to the ephemeral/durable execution mode and is not a published agent profile. No `AgentProfile`, `AgentProfileRef`, registry, profile promotion, or application publishing API exists. `AgentRuntime` is constructed with a validated `HarnessConfig` and injected implementations; its canonical command is `start(RunInput) -> RunReceipt`, while `subscribe`, `get_run`, `steer`, `cancel`, and `resume` remain separate. The canonical runtime construction contract is defined in Section 4. Implementation in P01 must conform to this contract. DOC-017 uses the same construction and identity binding; no alternative implicit identity source is permitted.

**Capability control:** Registration of descriptors is side-effect-free. Tool Catalog is authoritative for executable tool metadata; the capability registry describes optional implementation availability and dependencies. Enabling a capability grants no execution authority. Plugin activation occurs after compatibility and privilege checks; every sensitive dispatch still passes the kernel policy gate. Disabled optional services cause no implicit fallback or permission expansion. Secrets appear only as opaque references in the snapshot.

