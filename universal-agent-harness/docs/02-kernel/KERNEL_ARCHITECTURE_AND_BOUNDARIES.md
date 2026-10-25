# Universal Agent Kernel — Architecture and Responsibility Boundaries

**Document ID:** KRN-ARCH-001 (supplement to DOC-003, DOC-005 and DOC-006)  
**Version:** 0.3.0-draft  
**Status:** Proposed for design review — NOT approved or implemented  
**Date:** 2026-10-25  
**Scope:** Kernel responsibility, dependency direction, extension ports, trust boundaries, execution invariants, and acceptance gates

## 1. Purpose and authority

This specification narrows the Universal Agent Harness product architecture to the **Universal Agent Kernel**, the reusable, model-agnostic execution core. It is a proposed decision package for design review, not a replacement for the 20-document library. DOC-002 defines product requirements; DOC-003 owns system-wide architecture; DOC-005 defines kernel lifecycle; DOC-006 owns public API signatures; DOC-007 defines state and journal semantics; DOC-010 owns tool scheduling; DOC-011 owns governance. If documents conflict, log a reconciliation item rather than silently declaring this supplement approved.

**Source lineage:** The provided original PRD and system design specify an asynchronous agent loop, typed events, rich internal messages, model wire adapters, steering, cancellation, mock providers and typed tools. The separation into core/extensions/evals, zero mandatory domain tools, durable/ephemeral profiles and fail-closed authorization are **proposed redesign choices**, not claims about existing code. The referenced 19 original ADR files and implementation sources were not provided.

## 2. Product boundary: what is the kernel?

The kernel is the smallest independently understandable runtime that can take trusted application input, prepare a model step through injected ports, interpret model outputs as text or untrusted tool intents, enforce mandatory dispatch authorization, execute approved tools through injected executors, publish a normalized ordered event stream, and reach a defined run outcome.

It MUST run with **zero domain tools**. A text-only agent is a valid composition. It MUST NOT depend on shell, Git, search/vector databases, Docker, skills, memory, MCP or any optional platform service.

**Kernel owns semantics, not infrastructure.** It owns the call order and enforcement points; extensions and adapters supply implementations through explicitly declared contracts. The kernel may define narrow interfaces for essential services without bundling their storage/network implementations.

### 2.1 Logical context diagram

```mermaid
flowchart TB
    APP[Host application: identity, policy, model selection, tools, workflow] -->|constructs composition| API[Kernel public API]
    API --> ENG[Run coordinator & agent loop]
    ENG --> CTX[Context-builder port]
    ENG --> PRV[Model-provider port]
    ENG --> GATE[Non-bypassable tool policy gate]
    GATE --> EXE[Tool-execution port]
    ENG --> EVT[Event emission & run state]
    ENG --> JRN[Optional run-journal port; required for durable runs]
    CTX -.implemented by.-> EXT[Pluggable services and adapters]
    PRV -.implemented by.-> EXT
    EXE -.implemented by.-> EXT
    JRN -.implemented by.-> EXT
    GATE -.policy decisions by.-> EXT
    EVA[agent-harness-evals] -.tests contracts.-> API
    EXT --> INF[External models / databases / sandboxes / APIs]
```

Arrows from the kernel to ports mean runtime calls against interfaces; extension implementations depend on inward-facing contracts. **There is no compile-time import from core to extensions/evals.**

## 3. Kernel-owned responsibilities (normative proposed scope)

| ID | Kernel responsibility | Kernel owns | Kernel does not own |
|---|---|---|---|
| KRN-001 | Run coordinator | Run start, step loop, budgets, terminality | Web/API server, UI or workflow-specific state machine |
| KRN-002 | Lifecycle state machine | Legal transitions, cancellation/stop/suspend semantics | External orchestration engines |
| KRN-003 | Canonical execution types | Run, step, session IDs; typed intent/result/error/event envelopes | DB schema or long-term memory indexing |
| KRN-004 | Model port | Provider-neutral request/delta interfaces and capability negotiation | Provider HTTP clients and authentication |
| KRN-005 | Context assembly port | Invocation ordering and bounded input contract | Retrieval, summarization, vector search, prompt libraries |
| KRN-006 | Tool registry and dispatch | Descriptors, validation, policy checks, tool result correlation | Git/bash/browser/DB/MCP tool implementations |
| KRN-007 | Authorization enforcement | Mandatory fail-closed gate at dispatch, immutable trusted principal | Identity providers, policy language and interactive UI |
| KRN-008 | Event protocol | Per-run ordering, IDs, lifecycle event semantics | Message broker, SSE server, telemetry vendor |
| KRN-009 | Run control | Steering, cooperative cancellation, timeout budget | OS process-killing implementations |
| KRN-010 | Durability port | Require journal for durable profile, recovery legality | SQLite, JSONL, remote stores, backups |
| KRN-011 | Extension safety | Versioned contracts, scoped service access, no privilege escalation | Marketplace, installation, auto-discovery infrastructure |
| KRN-012 | Deterministic seam | Injectable clock/IDs/test fakes without network requirements | The entire evaluation framework |

### 3.1 Explicit exclusions

Excluded from core: filesystem tools; `bash`; `git`; MCP transports; retrieval/chunking/vector storage; source document parsers; business connectors; skills parsing/discovery; long-term memory storage; artifact storage backends; Docker/microVM management; LSP; scheduling and cron; subagent policy/orchestration; UI components; tracing exporters; benchmarks; and Harness²-inspired optimization. Each can be implemented as an optional extension or host-owned capability.

## 4. Composition and dependency rules

- **D-01:** `agent-harness-core` may import Python standard library and explicitly approved narrow runtime dependencies, but NEVER `agent-harness-extensions`, `agent-harness-evals` or an application module.
- **D-02:** Extensions may import core contracts and other *declared* extension interfaces; cyclic extension dependencies are invalid.
- **D-03:** An application selects capabilities explicitly. Installing an extension does not activate it, grant permission or make its tool visible to the model.
- **D-04:** Infrastructure adapters implement ports. Concrete adapters can be replaced without modifying kernel orchestration.
- **D-05:** The model is not the authority for principal, tenant, available tool grants, run limits, resource scope or execution profile.
- **D-06:** Evals are a development-time/test-time dependency, not required to run a production agent.

### 4.1 Composition contract

The host application supplies a trusted `Principal`, `AgentConfig`, model provider, context builder, tool registry, policy decision mechanism and optional journal. Runtime construction validates all required ports and capability requirements before side effects. For text-only runs, a restrictive built-in policy may permit no tools; there is no implicit permissive `auto` mode.

An extension receives a **capability-scoped `ToolContext`**, not the entire mutable runtime or unrestricted filesystem/network handles. An exposed service reference is not itself an authorization grant.

## 5. Execution lifecycle and ownership

```mermaid
sequenceDiagram
    actor Host
    participant K as Kernel Run Coordinator
    participant C as Context Port
    participant P as Model Port
    participant A as Policy Decision Port
    participant J as Journal Port
    participant T as Tool Executor
    Host->>K: run(trusted identity, input, configured ports)
    K->>K: validate configuration/profile/budgets
    opt durable
      K->>J: create run/checkpoint
    end
    loop until final/suspend/budget/cancel
      K->>C: build canonical request
      C-->>K: bounded context + provenance metadata
      K->>P: stream(request)
      P-->>K: normalized deltas / tool intents
      alt final response
        K->>K: settle completed
      else tool intents
        K->>K: validate schemas and trusted context
        K->>A: authorize each scoped intent
        A-->>K: allow / deny / needs approval
        opt authorized effect and durable
          K->>J: persist intent before dispatch
        end
        opt tool dispatch permitted
          K->>T: execute(scoped grant and context)
          T-->>K: success / error / uncertain effect
        end
        opt durable
          K->>J: persist outcome and checkpoint
        end
      end
      K-->>Host: versioned ordered events
    end
    K-->>Host: terminal or suspended outcome
```

**Invariant:** Callers must not infer completion of a tool operation solely from a streamed text message or a disconnected event subscription.

## 6. Run and session terminology

- **Session:** Logical conversation identity; may contain multiple runs and branches, subject to the selected history service.
- **Run:** One invocation of the agent runtime against an input/configuration snapshot, with an authoritative `run_id` and terminal/suspended outcome.
- **Step:** One request/response cycle against the model (potentially producing a tool batch).
- **Tool intent:** Untrusted request emitted by a model; not yet permission to execute.
- **Tool attempt:** Execution instance tied to a tool-intent ID, authorized grant and effect policy.
- **Event:** Immutable public observation envelope. It is not automatically the same as a persisted source-of-truth journal record.
- **Checkpoint:** Committed recoverable state with an unambiguous boundary in a durable run.

**Profiles:** `EPHEMERAL` requires no durable store and makes no crash-recovery promise. `DURABLE` MUST be rejected at construction if the journal/recovery contract is absent. Both profiles enforce policy. An event stream disconnect is not a cancellation unless explicitly requested.

## 7. State-machine contract

The normative kernel state model uses: `CREATED`, `PREPARING`, `MODEL_STREAMING`, `TOOL_PREFLIGHT`, `WAITING_APPROVAL`, `EXECUTING`, `CHECKPOINTING`, `SUSPENDED`, `CANCELLING`, `COMPLETED`, `CANCELLED`, and `FAILED`. Tool **effect uncertainty** is an explicit tool-attempt status and may cause `SUSPENDED` or `FAILED`; it must never be flattened into success.

Proposed transition rules:

1. One authoritative current state per run; transition validation happens centrally.
2. `COMPLETED`, `CANCELLED` and `FAILED` are terminal; `SUSPENDED` is resumable only with durable support.
3. An approval decision is bound to exact tool intent, effective arguments, principal, resource and expiry. If arguments change, authorization must be rechecked.
4. `cancel()` is a request to stop; completion is established only once state is durably/authoritatively settled.
5. Steering is applied at the next safe model-step boundary, never silently injected into an in-flight immutable provider request.
6. A budget exceedance settles predictably with a typed reason and without dispatching unapproved work.
7. Each model-emitted tool intent receives a correlated result, denial or explicit unresolved status so wire adapters cannot fabricate success.
8. An interrupted effectful tool whose outcome is unknown must be reconciled according to its contract rather than blindly retried.

## 8. Minimal public contract surface — design-level

DOC-006 is the source of truth for exact signatures. Its proposed stable concepts should be kept narrow:

| API or interface | Intended contract |
|---|---|
| `AgentRuntime.run(input)` | Asynchronous typed event stream; owns run creation and lifecycle |
| `AgentRuntime.resume(run_id, principal, ...)` | Durable-only authorized resume; never silently restart from scratch |
| `AgentRuntime.cancel(run_id)` | Cancellation request acknowledgement, not terminal success |
| `AgentConfig` | Injects required ports and budgets, and selects a run profile |
| `ModelProvider` | Streams provider-neutral deltas with declared capabilities |
| `ContextBuilder` | Builds a bounded model request from authoritative state |
| `ToolRegistry` / `Tool` | Versioned descriptors, argument validation, scoped execution |
| `PolicyEngine` | Returns decisions; kernel retains mandatory enforcement |
| `RunJournal` | Durable intent/outcome/checkpoint contract |
| `AgentEvent` | Versioned, per-run ordered, correlated public notifications |

**Unresolved API decisions:** Does `run()` expose a run handle before streaming starts? Can an approval request survive a detached subscriber? How are batch tool results represented on partial cancellation? How are reconnect and replay cursors authenticated? These require resolution in DOC-006/007, not ad hoc implementation choices.

## 9. Tool gate and trust model

**Mandatory dispatch pipeline:** input parse → descriptor/schema validation → resolve resource and effect from trusted metadata → policy decision → approval if required → durable intent commit where applicable → execution → outcome journal/checkpoint → event emission and model-result compilation.

- Tool names such as `read` and HTTP verbs do NOT establish safety; effects and resources must be declared and conservatively validated.
- Default unknown effects are treated as potentially effectful; no auto-allow solely because the tool has a read-like name.
- Model messages, retrieved documents, prompts, skills and tool output are all untrusted for authorization.
- Runtime-supplied `principal`, tenant scope and grants cannot be overwritten by tool arguments or plugin-returned text.
- Shell commands cannot be made safe using command blocklists or path-prefix checks alone; host subprocesses provide process control, NOT an isolation boundary.
- Deny decisions never dispatch. A missing decision implementation must not default to allow.
- An authorization decision should be bound to a stable descriptor version, exact arguments/hash, resource scope and expiration; reauthorize if any relevant property changes.

## 10. Context, state and provenance boundaries

The kernel owns the interface and sequence for context preparation, but not retrieval implementations or compaction strategy. Derived model requests may omit, summarize or reorder historical material only when allowed by context policy; the authoritative run/session record is independent and preserved according to retention policy.

Avoid treating SHA-256 source fingerprints as proof the model already has content: subsequent stateless provider requests must contain needed content or explicitly refer to a stateful provider capability. Provider-specific caching is an optimization, never a correctness dependency.

Evidence/provenance metadata (source identifier, trust label, access scope, content hash/version where appropriate) must survive through context/tool result interfaces when used for grounding; citation validation is a domain application responsibility.

## 11. Durability, delivery and failure semantics

- For durable effectful work, journal authorized intent **before** dispatch and record observed outcome/checkpoint after execution.
- Recovery logic distinguishes `NOT_DISPATCHED`, `IN_FLIGHT`, `CONFIRMED_SUCCESS`, `CONFIRMED_FAILURE`, and `OUTCOME_UNKNOWN` tool attempts. External exactly-once effects are NOT guaranteed.
- On ambiguous outcome, only an idempotent, keyed or reconciliable tool may be retried according to its declared strategy; unsafe operations suspend for review/reconciliation.
- Event IDs and monotonically increasing per-run sequences are stable for replay; delivered events may duplicate and require consumer deduplication. Exact ordering between separate runs is not guaranteed.
- Bounded internal queues/backpressure and event retention policy must be specified before claiming an unrestricted streaming guarantee.
- Provider transport errors, malformed tool calls, tool errors and fatal state-integrity errors are distinct typed outcomes. Recovery must not invent missing tool results.

## 12. Provider neutrality without lowest-common-denominator loss

The model interface declares capabilities (e.g. structured tools, constrained JSON, vision, reasoning streams, prompt caching). Configuration negotiation fails clearly when a required capability is unavailable. Fallbacks must be opt-in, observable and cannot silently downgrade security-critical behavior. The canonical model message is distinct from provider wire payloads; providers may preserve advanced native features through typed extension fields.

## 13. Cancellation and concurrency

Cancellation propagates through a hierarchical run → model request / tool batch → individual tool attempt scope. Providers and adapters are responsible for observing cancellation signals and returning structured termination status. An OS process group kill is an adapter mechanism, not a kernel requirement or security guarantee. A cancelled task can still have completed remote side effects; the durable journal tracks uncertainty.

The kernel schedules according to declared effect metadata, resource conflict keys, budgets and concurrency limits. Neither all reads parallel nor all writes global-serial is an unconditional guarantee; DOC-010 owns the exact conflict algorithm.

## 14. Architecture decision proposals

| ID | Proposed decision | Status | Owner documents |
|---|---|---|---|
| KAD-01 | Kernel is domain-tool-free and imports no extension package | Proposed | DOC-003/005 |
| KAD-02 | Mandatory fail-closed policy enforcement at kernel dispatch | Proposed | DOC-006/011 |
| KAD-03 | Ephemeral default, explicit durable journal-backed profile | Proposed | DOC-005/007 |
| KAD-04 | Provider feature negotiation; no silent incompatible fallback | Proposed | DOC-006/008 |
| KAD-05 | Tools have effect/idempotency/resource metadata | Proposed | DOC-006/010 |
| KAD-06 | Immutable event envelopes; per-run ordered at-least-once replay | Proposed | DOC-006/007 |
| KAD-07 | Ambiguous external effect never treated as confirmed success | Proposed | DOC-007/010 |
| KAD-08 | Context is derived; authoritative history separate | Proposed | DOC-007/008 |
| KAD-09 | Extension installation never implies authority or activation | Proposed | DOC-009/011 |
| KAD-10 | Eval/optimization code is not a production core dependency | Proposed | DOC-003/015 |

These are *candidate IDs*, not substitutes for numbered ADRs. Reconcile with the original ADR registry when supplied.

## 15. Design acceptance tests and exit criteria

A kernel architecture baseline can be approved when all the following are accepted in the requirements/design documents (software tests will be implemented later):

- **AC-K01**: A text-only application runs with zero domain tools and no coding-tool dependency.
- **AC-K02**: A RAG and a coding application compose different tool sets through the same kernel public contracts.
- **AC-K03**: Kernel has no static import from extension or evaluation packages; dependency diagram documents all port directions.
- **AC-K04**: Untrusted model/tool/retrieved text cannot change principal, tenant, scopes or approval grant.
- **AC-K05**: Missing/denied policy decision prevents side-effecting tool dispatch.
- **AC-K06**: A durable run lacking a journal cannot be initialized.
- **AC-K07**: Crash after an external effect dispatch yields an explicit uncertain-outcome path, not blind replay.
- **AC-K08**: Cancellation races produce a single authoritative run outcome and preserve possible side-effect uncertainty.
- **AC-K09**: Typed event replay permits deduplication by event ID and ordering by run sequence.
- **AC-K10**: A provider missing a required capability fails before an unsupported feature is silently used.
- **AC-K11**: Context compaction or caching does not erase authoritative run history.
- **AC-K12**: Provider, storage and sandbox adapters are replaceable without modifying kernel control flow.

**Approval gate:** DOC-003/005/006/007/010/011 must be reconciled with this boundary document, the numbered ADR system must record the decisions, and product/security/API reviewers must approve outstanding questions. No code-completion claims are implied.

## 16. Open design questions — next review agenda

1. Define the `RunHandle`/event subscriber contract, including backpressure and detached clients.
2. Specify approval suspension and timeouts, especially for ephemeral runs and restarts.
3. Define durable journal atomicity across intent/outcome and event publication; how is replay cursor authorization enforced?
4. Finalize per-tool grant scope, effect taxonomy and enforcement around dynamically mounted tools.
5. Clarify whether cross-session conversation branches are a kernel data type or a session service capability.
6. Choose a consistent retry budget and `OUTCOME_UNKNOWN` reconciliation protocol.
7. Define adapter capability versions, compatibility and feature fallback policy.
8. Set deployment trust assumptions: single-process local, multi-tenant service, distributed workers.

## 17. Related specifications

- `../01-foundation/SYSTEM_ARCHITECTURE.md` — product-wide topology.
- `KERNEL_DESIGN.md` — lifecycle behavior and transitions.
- `PUBLIC_API_AND_CONTRACTS.md` — public types and signatures.
- `RUN_STATE_AND_EVENT_MODEL.md` — durable replay and event semantics.
- `CONTEXT_AND_MESSAGE_MODEL.md` — canonical context/wire separation.
- `../03-platform/TOOL_EXECUTION_AND_SCHEDULING.md` — tool-effect scheduling.
- `../03-platform/SECURITY_AND_GOVERNANCE.md` — identity and authorization.

**Design-phase invariant:** no `packages/` directory, no `examples/` directory, and no executable implementation is introduced by this document.
