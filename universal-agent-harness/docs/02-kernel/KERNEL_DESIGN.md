# DOC-005 — Universal Agent Kernel Lifecycle and State Machine

**Version:** 0.4.0-design-candidate  
**Status:** Specification finalized for cross-document design review; **not formally approved or implemented**  
**Date:** 2026-10-25  
**Scope:** Normative *proposed* runtime semantics for `agent-harness-core`  
**Architecture baseline:** `KERNEL_ARCHITECTURE_AND_BOUNDARIES.md` (v0.3.0)  
**Companions:** DOC-002, DOC-003, DOC-006, DOC-007, DOC-010, DOC-011.

> **Source distinction:** The legacy system design provides the coroutine-loop, streaming, tool-preflight, approval, steering, cancellation and sandbox-termination concepts. The extended durable recovery, trust, concurrency, and finalization rules below are **new design decisions proposed for the new universal kernel**. They have not been verified against implementation.

## 1. Scope, authority, and behavioral model

This document is authoritative **within the proposed design** for runtime state names, legal transitions, step boundaries, and terminal/suspend conditions. DOC-006 owns public API signatures and payload schemas; DOC-007 owns journal and replay storage guarantees; DOC-010 owns tool effect classification and scheduler; DOC-011 owns policy authorization. Kernel always enforces the policy gate; implementation of policy, provider, context, journal, approval broker and executor is injected. Domain operations are not part of the kernel.

**Terminology**
- **Session:** optional logical conversation grouping; not an active computation.
- **Run:** one agent execution instance, uniquely identified by `run_id`; owns exactly one state machine and one run-scoped event sequence.
- **Model step:** one complete model request/response attempt, including streaming; its call count and consumed budget are explicit.
- **Tool intent:** model-proposed operation; never itself an authorization decision.
- **Tool attempt:** authorized dispatch attempt with a stable attempt ID and recorded effect status.
- **Approval:** a bounded, scoped authorization decision tied to specific canonical intent and identity.
- **Checkpoint:** consistent durable snapshot/journal position, not merely emitting a `turn_end` event.
- **Subscriber:** event stream client, distinct from run ownership.

## 2. Canonical states and status classification

| State | Class | Invariant |
|---|---|---|
| `CREATED` | Active | Identity, run policy and profile validated; no provider call started. |
| `PREPARING` | Active | Assemble model context and provider request; budget and cancellation checked. |
| `MODEL_STREAMING` | Active | Exactly one active model-response attempt per run; incomplete tool calls are not executable. |
| `TOOL_PREFLIGHT` | Active | Validate canonical arguments, trusted tool metadata, resource scopes and policy for every intent. |
| `WAITING_APPROVAL` | Waiting | No guarded tool dispatched until matching approval grant is validated. |
| `EXECUTING` | Active | Authorized tool attempts running under effect-aware scheduling. |
| `CHECKPOINTING` | Active | Persist outcomes/checkpoint where durable; settle step and emit ordered records. |
| `RECOVERING` | Active (durable only) | Recover journal ownership and reconcile incomplete attempts before new effects. |
| `CANCELLING` | Active | Cancellation requested; stop dispatch, propagate cancellation, settle known/unknown effects. |
| `SUSPENDED` | Nonterminal parked | No active run-owned execution; durable checkpoint and resume prerequisites retained. |
| `COMPLETED` | Terminal | Agent has naturally completed with no unresolved side-effect ambiguity. |
| `CANCELLED` | Terminal | Run stopped with known settled effects; cancellation is **not** rollback. |
| `FAILED` | Terminal | Cannot safely continue, or a nonrecoverable runtime/policy/provider failure occurred. |

**Reason codes**, distinct from states: `NORMAL`, `MAX_STEPS`, `MAX_TOOL_CALLS`, `TIME_BUDGET`, `TOKEN_BUDGET`, `APPROVAL_EXPIRED`, `PROVIDER_ERROR`, `POLICY_DENIED`, `EFFECT_UNCERTAIN`, `HOST_SHUTDOWN`, `CANCEL_REQUESTED`, `UNSUPPORTED_CAPABILITY`, `RECOVERY_FAILED`. `BUDGET_EXCEEDED` and `REQUIRES_RECONCILIATION` from earlier DOC-005 are now **reason/outcome classifications**, not competing top-level states: exhaustion settles `FAILED` unless the configured durable policy explicitly parks at `SUSPENDED`; uncertain external effects must park `SUSPENDED` when recovery is viable, otherwise settle `FAILED` with unresolved-attempt evidence. No budget exhaustion is recorded as `COMPLETED`.

## 3. Canonical state diagram

```mermaid
stateDiagram-v2
    [*] --> CREATED
    CREATED --> PREPARING: valid start
    PREPARING --> MODEL_STREAMING: request ready
    MODEL_STREAMING --> TOOL_PREFLIGHT: complete tool intents
    MODEL_STREAMING --> COMPLETED: final model answer
    TOOL_PREFLIGHT --> WAITING_APPROVAL: approval required
    TOOL_PREFLIGHT --> EXECUTING: permitted intents
    TOOL_PREFLIGHT --> CHECKPOINTING: all intents denied / errors
    WAITING_APPROVAL --> EXECUTING: scoped approval valid
    WAITING_APPROVAL --> CHECKPOINTING: denied or expired
    WAITING_APPROVAL --> SUSPENDED: durable wait handoff
    EXECUTING --> CHECKPOINTING: attempts settled
    CHECKPOINTING --> PREPARING: next model step
    CHECKPOINTING --> COMPLETED: explicit successful completion
    CHECKPOINTING --> SUSPENDED: recoverable unresolved effect
    SUSPENDED --> RECOVERING: authorized resume
    RECOVERING --> PREPARING: safe state reconstructed
    RECOVERING --> WAITING_APPROVAL: pending approval restored
    RECOVERING --> SUSPENDED: unresolved attempt / handoff
    CREATED --> CANCELLING: cancel
    PREPARING --> CANCELLING: cancel
    MODEL_STREAMING --> CANCELLING: cancel
    TOOL_PREFLIGHT --> CANCELLING: cancel
    WAITING_APPROVAL --> CANCELLING: cancel
    EXECUTING --> CANCELLING: cancel
    CHECKPOINTING --> CANCELLING: cancel
    CANCELLING --> CANCELLED: effects settled
    CANCELLING --> SUSPENDED: effect uncertain (durable)
    CANCELLING --> FAILED: unrecoverable ambiguity
    CREATED --> FAILED: invalid start
    PREPARING --> FAILED: unrecoverable error
    MODEL_STREAMING --> FAILED: unrecoverable error
    TOOL_PREFLIGHT --> FAILED: integrity failure
    CHECKPOINTING --> FAILED: unrecoverable error
    RECOVERING --> FAILED: corrupted state
    COMPLETED --> [*]
    CANCELLED --> [*]
    FAILED --> [*]
```

**Exceptional transitions:** Active states may enter `FAILED` on fatal integrity errors and `CANCELLING` upon cancellation request even when not explicitly repeated in the diagram. `SUSPENDED` may be administratively closed by an authorized operation only through a persisted resolution transition; not by silently relabeling it complete. `WAITING_APPROVAL` in an ephemeral run cannot suspend across process loss.

## 4. Transition table and guards

| From | Trigger | Guard / atomic requirement | To | Required outcome |
|---|---|---|---|---|
| `CREATED` | start | Valid config, identity and required capabilities | `PREPARING` | Emit/persist run-start. |
| `PREPARING` | context ready | Limits and provider negotiation satisfied | `MODEL_STREAMING` | Immutable effective request. |
| `MODEL_STREAMING` | final response | No pending complete tool intents | `COMPLETED` | Commit final message and terminal event in order. |
| `MODEL_STREAMING` | complete tool calls | Provider response settled and arguments parsed | `TOOL_PREFLIGHT` | Immutable proposed intents. |
| `TOOL_PREFLIGHT` | needs approval | Trusted policy decision requests approval | `WAITING_APPROVAL` | Bounded approval request, no dispatch. |
| `TOOL_PREFLIGHT` | allowed | Scope, policy, effect classification valid | `EXECUTING` | Durable intents committed before effectful dispatch. |
| `TOOL_PREFLIGHT` | all rejected | Structured tool denials/errors prepared | `CHECKPOINTING` | No rejected tool executed. |
| `WAITING_APPROVAL` | authorized response | Exact grant still valid; policy rechecked | `EXECUTING` | Prevent stale approval reuse. |
| `WAITING_APPROVAL` | denial/expiry | Decision recorded | `CHECKPOINTING` | Structured denial/expiry tool result. |
| `WAITING_APPROVAL` | durable park | Broker can be reconstructed from journal | `SUSPENDED` | Persist pending approval checkpoint. |
| `EXECUTING` | all attempts settled | Results recorded, no unknown effect left unclassified | `CHECKPOINTING` | Every intent mapped to one result/status. |
| `CHECKPOINTING` | continue | Limits allow another model step | `PREPARING` | Commit step boundary. |
| `CHECKPOINTING` | successful terminate | No pending work/unknown effects | `COMPLETED` | Persist terminal status. |
| `CHECKPOINTING` | unresolved effect | Durable profile and recovery possible | `SUSPENDED` | Preserve evidence and resume condition. |
| `SUSPENDED` | resume | Durable, identity authorized and lease acquired | `RECOVERING` | Replay/reconstruct state. |
| `RECOVERING` | consistent state | All outstanding effects reconciled or safely deferred | `PREPARING` | No blind unsafe replay. |
| any active | cancel requested | Dispatch gate closes immediately | `CANCELLING` | Signal provider/executor; record request. |
| `CANCELLING` | quiesced & known | All dispatched effects settled or recorded as resolved | `CANCELLED` | Terminal cancellation (never promise rollback). |
| `CANCELLING` | effect unknown | Durable reconciliation can be performed | `SUSPENDED` | Preserve UNCERTAIN attempts and resolution tasks. |
| active/recovering | fatal failure | Recovery unsafe or integrity lost | `FAILED` | Explicit error and pending-effect metadata. |

## 5. Run initialization and model response contracts

1. Trusted host provides `Principal`, identity scopes and `RunInput`; model text never supplies these fields.
2. Validate `AgentConfig`, provider feature requirements, run profile and resource policies. A durable run **cannot** start without a compatible journal/recovery port.
3. Allocate run ID and event sequence; establish cancellation scope and bounded queues. A session may own multiple runs but concurrent mutation of the same authoritative session branch needs explicit serialization/fencing.
4. `prepare_request` builds model-visible context. Model history is a derivative of authoritative run state, not the authoritative record itself.
5. Receive streamed text and tool-call fragments; record intermediate progress without executing **partial** tool arguments. Tool intents become actionable only after the corresponding provider response is settled and validated.
6. If model returns no calls and a final response, terminate `COMPLETED` after authoritative record finalization. A refusal or structured model error has its own outcome classification; cannot masquerade as a successful external action.
7. Ensure each model step increments model-attempt counters once; provider retries are separately counted and audited.

## 6. Tool preflight, approval and execution barriers

Order: canonical decode -> typed schema validation -> resolve trusted tool descriptor/effects/resources -> policy decision -> optional approval -> reauthorize at dispatch -> commit durable intent if needed -> execute -> capture outcome/uncertainty -> checkpoint. Hooks may veto, narrow or annotate but **cannot** permit what policy denies, bypass canonicalization or rewrite principal. If a hook modifies proposed arguments, validate and reauthorize the final exact arguments.

- Tool intents from the same model response are correlated in input order. Scheduler may run only compatible effects in parallel; mutation scopes and concurrency keys take precedence over tool names.
- A rejected or missing tool ID generates a structured non-executed result; no fallback executable tool is selected by name similarity.
- Approval binds tool ID/version, argument digest, principal/tenant, resource, effect, policy version, expiry and attempt nonce; change invalidates the grant.
- A decision grant is necessary but insufficient when adapter access scope does not permit the operation. Backend is expected to independently enforce isolation/access controls.
- Tool attempt records distinguish `PROPOSED`, `AUTHORIZED`, `INTENT_COMMITTED`, `DISPATCHED`, `SUCCEEDED`, `FAILED`, `DENIED`, `CANCELLED`, `UNCERTAIN` (tool-attempt states, **not** run states).
- Tool errors normally become structured results so the agent may continue within run policy. Fatal journal, identity or integrity errors fail the run.

## 7. Durability, recovery, and journal/event ordering

For durable effectful calls, required order is: (1) persist validated authorized intent with stable attempt/idempotency metadata; (2) dispatch; (3) persist observed result **or** `UNCERTAIN`; (4) commit step/checkpoint and ordered event record; (5) publish to subscribers. Durable publication is derived from journal, not an unjournaled success notice. Storage transaction boundaries and concrete schema are owned by DOC-007.

Crash windows:

| Interruption | Recovery behavior |
|---|---|
| Before intent committed | No dispatch should have happened; safe to reconstruct and replan. |
| After intent, before known dispatch | Inspect persisted dispatch marker/lease; verify external state before retry if ambiguous. |
| After dispatch, before outcome commit | Classify `UNCERTAIN` and reconcile; never replay an unsafe operation blindly. |
| After outcome commit, before event delivery | Replay persisted events; **do not** reexecute tool. |
| During approval wait | Resume only with durable broker record, authorized identity and unexpired grant; otherwise reauthorize or deny. |
| While lease owned elsewhere | Reject concurrent active resumption or wait for fencing/lease handoff. |

Durable event replay is **at least once**, ordered by monotonically increasing per-run `sequence`, deduped by stable `event_id`. Ephemeral streams have ordered emission but no crash replay contract. Subscriber disconnect alone does not cancel the run. The caller configures disconnect behavior, event retention, and bounded backpressure; overflow must surface an explicit event-gap/reconnect condition rather than silently dropping authoritative records.

## 8. Steering, cancellation and shutdown

- `steer()` enqueues authenticated guidance in receipt order and inserts it at the **next request boundary**; it never mutates an ongoing model request. Steering after a run becomes terminal is rejected. Replay-safe durable steering must journal insertion and deduplication before acknowledgment.
- `cancel()` records an intent to cancel and closes future tool dispatch. Cancellation is asynchronous; `CancelResult(requested)` is not terminal. Provider streams and executor tasks receive cooperative stop, followed by scoped forceful termination only where available.
- If no effect remains unknown after stopping, finalize `CANCELLED`; cancellation never reverses committed side effects. If external effect outcome is uncertain, suspend a durable run pending reconciliation or fail with explicit unresolved-effect evidence when no recovery channel exists.
- Cancellation arriving concurrently with a final model answer must resolve via one ordered state transition and produce exactly one **authoritative** terminal record, even if delivery retries duplicate it.
- On shutdown, durable runs checkpoint and park where safe; ephemeral runs may cancel/fail with no recovery guarantee. Shutdown of an event subscriber is not synonymous with runtime shutdown.

## 9. Limits, retry classification, and finish hooks

Enforce `max_model_steps`, `max_tool_calls`, wall-clock timeout and token/cost limits at safe boundaries; do not begin another model/tool dispatch if its required budget is exhausted. Provider transient retries use an explicit retry policy and do not repeat already-effectful tools. Limit exhaustion yields `FAILED` with its precise reason, or `SUSPENDED` under an explicitly configured durable continuation plan. `finish_turn` may recommend `continue` or `end` only if no higher-priority policy, cancellation, limit or uncertain-effect condition overrides it. It cannot override a mandatory terminal failure or invent success.

## 10. Events and observability invariants

Minimum semantic events: `run_started`, `model_step_started`, `model_delta`, `model_step_finished`, `tool_preflight`, `approval_requested`, `approval_resolved`, `tool_started`, `tool_progress`, `tool_finished`, `checkpoint_committed`, `run_suspended`, `run_resumed`, `run_finished`. These are **logical event names** pending public naming freeze in DOC-006. All persisted envelope records carry schema version, event ID, run ID, sequence, timestamp and correlation IDs. Never emit sensitive raw arguments or unredacted tool outputs to general subscribers by default.

Exactly one authoritative `run_finished` record is committed for each terminal run. `SUSPENDED` emits `run_suspended`, not `run_finished`. Run event order is guaranteed per run, not across runs; a subscriber may receive duplicates due to retry/replay. Backpressure and redaction policy remain platform-owned adapters subject to core invariants.

## 11. Threat and error handling matrix

| Case | Expected behavior |
|---|---|
| Prompt injection in tool content | Treat as data; cannot change policy/principal. |
| Unknown requested tool | Structured denial; no tool dispatch. |
| Invalid tool args / ambiguous repair | Reject, annotate, optionally let model retry within budget. |
| Policy unavailable | Fail closed for tool dispatch; surface typed policy error. |
| Approval expires or changes scope | Reject stale grant; no effectful execution. |
| Provider stream drops mid-tool-fragment | Discard incomplete fragment; retry model only under configured budget. |
| Noncooperative running process | Request cancellation, use executor-specific termination; preserve uncertainty. |
| Tool returns huge/sensitive output | Store scoped artifact, redact and bound model-visible preview. |
| Journal failure before dispatch | Do not dispatch effectful operation. |
| Journal failure after dispatch | Preserve uncertain state; avoid unverifiable success claims. |
| Double resume by workers | Lease/fence allows one active owner; reject stale owner dispatch. |
| Event subscriber disconnect | Continue or cancel only according to configured disconnect ownership policy. |

## 12. Acceptance tests (design gates, not executed)

| ID | Scenario | Passing result |
|---|---|---|
| LC-01 | Text-only ephemeral run | Ordered start/step/final completion; no journal required. |
| LC-02 | Two read-only compatible tools | Parallel dispatch allowed; results aligned to intent IDs. |
| LC-03 | Conflicting writes | Serialized by effect/resource policy. |
| LC-04 | Unknown or malformed tool | Rejected without execution. |
| LC-05 | Policy denied/unavailable | Zero unauthorized tool dispatches. |
| LC-06 | Approval granted / denied / expires | Exact request binding, recheck, deterministic outcomes. |
| LC-07 | Cancel during provider streaming | No incomplete arguments executed; terminal cancellation if effects settled. |
| LC-08 | Cancel after external dispatch | UNCERTAIN recorded; durable run parked for reconciliation. |
| LC-09 | Durable crash at five journal windows | No blind unsafe repeat; reconstructed safe state. |
| LC-10 | Duplicate replay/subscriber reconnect | Stable event IDs, ordered sequence, idempotent consumption. |
| LC-11 | Two resume workers | Single fenced active owner. |
| LC-12 | Token/step/time budget exhaust | Precise non-success status and reason. |
| LC-13 | Steering mid-model or tool | Applied at next request boundary in ingress order. |
| LC-14 | Hooks attempt privilege escalation | Denied by kernel enforcement. |
| LC-15 | Event publication fails after commit | Replayed without duplicate tool execution. |
| LC-16 | Session branching/race | One authoritative branch ordering; no cross-run leakage. |
| LC-17 | Terminal/cancel race | Exactly one authoritative terminal state. |
| LC-18 | Ephemeral resume attempt | Typed `ResumeUnsupported` error. |

## 13. Resolved design inconsistencies from v0.2.0

1. Prior DOC-005 used both `MODEL_RUNNING` and `MODEL_STREAMING`. Canonical name: **`MODEL_STREAMING`**; model attempt may internally wait for first chunk.
2. Prior document used `TOOL_DISPATCHING` / `TOOL_SETTLING` versus `EXECUTING` / `CHECKPOINTING`. Canonical run states are **`EXECUTING`** and **`CHECKPOINTING`**; dispatch/settling are subordinate tool attempt events.
3. Prior document mixed `SUCCEEDED`, `COMPLETED`, `BUDGET_EXCEEDED` and `REQUIRES_RECONCILIATION`. Run terminal state is **`COMPLETED`** (not `SUCCEEDED`); budget exhaustion is `FAILED` with reason or explicit durable `SUSPENDED`; uncertainty remains an attempt status, with run `SUSPENDED`/`FAILED`.
4. Prior notes described `WAITING_APPROVAL` as either transient/durable without a resume rule. Now durable parked approval is **`SUSPENDED`** with a reconstructible approval request and no active execution.
5. Subscriber disconnect is independent from run termination, and cancellation request is separate from final `CANCELLED` state.

## 14. Design decisions and remaining approvals

**Candidate decisions to approve:** canonical state names; reason/status split; exact-one authoritative terminal record; mandatory pre-dispatch policy enforcement; durable intent-before-effect; no unsafe blind retries; subscriber/run ownership separation; next-boundary steering semantics; event replay at least once; hard-limit non-success settlement. These are recommended changes, not preexisting approved ADRs.

**Still requires owner sign-off / further specification:** exact public event strings and schema (`DOC-006`), journal transactions and fencing specifics (`DOC-007`), broker lease and approval token format (`DOC-011`), backpressure/disconnect defaults, timeout/grace periods, outcome taxonomy for model-only refusal, session branching protocol. Do not claim a production-grade durability guarantee until these contracts are reviewed and tested.

## 15. Cross-document traceability

| Owner | Conformance requirement |
|---|---|
| DOC-002 PRD | Requirements reference lifecycle outcomes and test IDs LC-01..LC-18. |
| DOC-003 Architecture | Kernel owns state and gate; adapters only implement interfaces. |
| DOC-006 Public API | `AgentRuntime`, `RunProfile`, `RunPolicy`, `RunInput`, `AgentEvent` align with lifecycle state names. |
| DOC-007 Run/Event | Journal/replay/checkpoint semantics implement transitions without weakening them. |
| DOC-010 Tool Execution | Tool attempt states and effect taxonomy remain separate from run states. |
| DOC-011 Security | Fail-closed authorization, scoped approval and no bypass by hooks/tools. |

## v0.8.0 consolidation — no new lifecycle states
The 13 canonical states remain unchanged. A cursor gap is subscriber transport state, not run state; transient provider deltas are not completion evidence. `RECOVERING` must verify checkpoint/journal integrity, lease fencing and unresolved effects before returning to execution. A durable model call may start only after committing its attempt/context manifest and relevant intent. Failure to persist or authorize must not dispatch an external operation.
