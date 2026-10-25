# DOC-007 — Run State, Event Model and Durable Recovery

**Document ID:** DOC-007  
**Version:** 0.6.0  
**Status:** Design-complete candidate — pending product, security, storage and API-owner approval  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Authority:** DOC-005 v0.4.0 defines lifecycle states and transitions; DOC-006 v0.5.0 defines public API and event names; this document defines persistent state, journal, replay, leases, recovery and retention semantics. DOC-010 defines tool effects; DOC-011 defines policy enforcement.

> **Design only.** All rules below are proposed normative contracts, not verified implementation behavior. `MUST`, `SHOULD`, and `MAY` express design requirements, not evidence of completion. The v0.5.0 archive is the source baseline; all new design choices are identified as proposals.

## 1. Goals, non-goals and invariants

**Goals:** (1) reconstruct authoritative run state after failure; (2) never mistake event delivery for execution; (3) prevent concurrent durable execution ownership; (4) prevent unsafe automatic replay of external effects; (5) provide ordered, access-controlled event replay; (6) retain audit evidence under explicit retention rules; (7) enable deterministic offline fault-injection tests.

**Non-goals:** guarantee physical exactly-once effects across arbitrary external APIs; durable persistence for ephemeral runs; distributed globally ordered events across runs; using a journal as long-term semantic memory; using model-generated statements as reconciliation proof; full rollback of external side effects; making SQLite itself a multi-host coordination service.

**Invariants:**

- **DST-01** A run has one stable `run_id`, immutable configuration/authorization fingerprints, one authoritative current state and a monotonically increasing `run_version`.
- **DST-02** A durable run's authoritative state is derived from committed journal transactions; materialized snapshots are caches, not alternative truth.
- **DST-03** `sequence` increases monotonically per run for *persisted public events*. `event_id` is stable through replay; journal internal positions may use separate offsets. A public event is delivered only after durable commit.
- **DST-04** Exactly one authoritative `run_finished` event can be committed for any terminal run; a suspended run is nonterminal and must not emit `run_finished`.
- **DST-05** No effectful tool dispatch occurs without preflight authorization and a committed durable intent record in durable mode. Approval grants must be revalidated before dispatch.
- **DST-06** Recovery never automatically repeats an `UNCERTAIN` non-idempotent effect. Reconciliation or explicit trusted operator resolution is required.
- **DST-07** A fencing epoch governs durable execution ownership. All state-changing durable writes are conditional on valid epoch and run version.
- **DST-08** `subscribe` observes/replays; `resume` changes execution state and requires exclusive fenced ownership. Subscriber disconnection does not cancel the run by default.
- **DST-09** Journal/retention failures fail closed for durable execution. Never downgrade an accepted durable run to ephemeral.
- **DST-10** Principal, tenant, data classification, access policy and evidence lineage are trusted host-supplied, never taken from model-generated tool arguments.

## 2. Canonical vocabulary and ownership

| Object | Stable identifier | Meaning / owner |
|---|---|---|
| `Session` | `session_id` | Logical conversation branch grouping; multiple runs may reference it; session history is not a run execution lock. |
| `Run` | `run_id` | One DOC-005 lifecycle instance, profile EPHEMERAL or DURABLE. |
| `ModelStep` | `model_step_id` | One provider attempt (including streaming) scoped to run. |
| `ToolCall` | `tool_call_id` | Proposal in a fully settled model response, not authority to dispatch. |
| `ToolAttempt` | `tool_attempt_id` | One dispatch attempt with effect classification, intent and outcome records. |
| `Checkpoint` | `checkpoint_id` | Durable recovery boundary linked to journal commit and immutable config. |
| `PublicEvent` | `event_id` + `(run_id, sequence)` | Versioned notification with stable identity, committed before delivery. |
| `JournalRecord` | `(run_id, journal_offset)` | Internal durable fact: intent, dispatch marker, result, approval, lease, command etc. |
| `RunLease` | `(run_id, fencing_epoch)` | Time-bounded exclusive executor ownership, not subscriber ownership. |
| `Artifact` | `artifact_id` | Protected, content-addressed or immutable referenced payload managed by an adapter. |

**State registry:** EXACTLY the DOC-005 list: `CREATED`, `PREPARING`, `MODEL_STREAMING`, `TOOL_PREFLIGHT`, `WAITING_APPROVAL`, `EXECUTING`, `CHECKPOINTING`, `RECOVERING`, `CANCELLING`, `SUSPENDED`, `COMPLETED`, `CANCELLED`, `FAILED`. `UNCERTAIN` is an attempt outcome, `EFFECT_UNCERTAIN` a reason code; neither is a fourteenth run state. A process crash is not itself a durable `FAILED` transition; recovery evaluates persisted facts.

## 3. Execution profiles

| Contract | EPHEMERAL | DURABLE |
|---|---|---|
| Provider/tool/runtime policy | Same mandatory validation & authorization | Same mandatory validation & authorization |
| State store | In-process sufficient | Required compatible `RunJournal` |
| Event observations | Ordered during live process; retention unspecified unless configured | Public committed event log and replay window; at-least-once delivery |
| Crash recovery | None | Fenced recoverable suspension/restart contract |
| Side-effect audit | Best-effort runtime telemetry | Intent-before-dispatch and persisted result/uncertainty |
| Approval | Live wait only | Can park as `SUSPENDED` with durable request |
| Recovery failure | Process state lost | Explicit recoverability failure, no silent downgrade |

`AgentConfig(profile=DURABLE, journal=None)` MUST be rejected before execution. The journal's capability handshake MUST verify atomic conditional transactions, stable IDs, ordered reads, and fencing support; a backend without these cannot advertise `DURABLE`.

## 4. Authoritative run record and journal model

**Logical records (not a prescribed SQL schema):**

| Record family | Fields and invariant |
|---|---|
| `RunHeader` | ID, session ID, trusted `tenant_id`/owner, profile, creation time, frozen policy/config/provider/tool schema fingerprints, current state/reason, `run_version`, last public `sequence`, latest checkpoint ref, retention class |
| `JournalEntry` | run ID, monotonic journal offset, record kind, immutable payload ref/digest, timestamp, causation, transaction ID, fencing epoch, schema version |
| `EventRecord` | DOC-006 `AgentEvent` envelope, monotonically increasing per-run public sequence, immutable `event_id`, encrypted/redacted payload or protected artifact reference |
| `ToolAttemptRecord` | tool call/attempt IDs, canonical args digest, effect class, resource scope, authorized policy version, stable idempotency key if supported, status & reconciliation metadata |
| `CheckpointRecord` | checkpoint ID, run ID, committed journal offset and public sequence, reducer/schema version, state/config hashes, pending approval/intent IDs, protected context/artifact refs |
| `LeaseRecord` | run ID, owner ID, integer fencing epoch, monotonic lease deadline, renewal token; backend must evaluate validity atomically |
| `ApprovalRecord` | approval ID, principal/tenant, argument/resource digest, policy version, expiry, resolution/request ID, decision record |
| `CommandReceipt` | `(run_id, actor_scope, command, request_id)` idempotency identity, accepted/rejected result and version/sequence when applicable |
| `RetentionManifest` | public replay floor, snapshot checkpoint, compacted ranges, retention expiry, legal hold and erasure metadata |

**Proposed identifiers:** opaque values; unique within documented scope. Stable `event_id` is generated on commit, not for each delivery. Timestamp is UTC informational only; ordering uses committed per-run sequence and journal offset, not wall clock. Journal records MUST be immutable after commit; corrections append compensating records and new state versions. A snapshot may be rebuilt from the journal and verified by digest.

**Privacy:** no raw secrets, tokens, confidential document contents or unredacted tool arguments in ordinary public events by default. Protected payloads live in separately authorized, encrypted artifact storage. Integrity hashes MUST NOT be mistaken for access controls. A snapshot or event query enforces tenant/run authorization independently.

## 5. Transaction boundaries, append ordering, and atomicity

The adapter MUST provide per-run compare-and-set mutation with `expected_run_version` and `expected_fencing_epoch`. One logical commit atomically:

1. validates current owner/fence, version and legal DOC-005 transition;
2. appends all relevant journal facts for that boundary;
3. assigns contiguous public event `sequence` values **only to retained authoritative public events**;
4. updates run state/version, pending-attempt indexes, and checkpoint pointer if present;
5. records command dedupe receipt, if processing an idempotent control command;
6. makes events eligible for publication **after** commit.

If any step fails, no partial authoritative mutation is visible. Publication uses a committed outbox scan; no success may be published from uncommitted memory. A checkpoint can be committed with the state update and journal position it describes; it MUST NOT point ahead of committed journal records.

**Durable effect dispatch protocol:**

```text
model tool proposal fully assembled
  -> validate syntax/schema and canonical resource/effect metadata
  -> authorize policy (+ exact approval when required)
  -> COMMIT tool_intent with tool_attempt_id, stable dedupe key,
     authorized scope, config digest and fencing epoch
  -> validate ownership and dispatch through adapter
  -> COMMIT attempt outcome SUCCESS | ERROR | UNCERTAIN
  -> COMMIT checkpoint + any public events + state transition
  -> publish committed events to subscribers
```

Tool `dispatch_started` markers are useful but **do not prove** whether a remote service acted; a crash at the dispatch boundary may be ambiguous even without a marker. The design does not claim an atomic cross-system transaction between the journal and an external API. Separate journal transactions between intent, result, and checkpoint are deliberate; recovery interprets those windows conservatively.

**Terminal commit:** atomically commit terminal run state, reason, any unresolved-attempt references, and the unique `run_finished` public event. Enforce terminal uniqueness through conditional mutation/unique key. Replaying an already committed finalization request MUST yield the original receipt, not a second terminal event.

**Failure case:** journal unavailable before dispatch => block new durable effects; journal unavailable after uncertain dispatch => stop further dispatch and enter fail-safe process mode until the journal can record uncertainty or an operator can recover from retained intent. Do not claim `COMPLETED` or emit an uncommitted final event.

## 6. Legal checkpoint boundaries and content

Checkpoint candidate points: after accepted `start`/run creation; after a fully settled model step; after tool result/uncertainty classification; when parking an approval; when suspending for handoff or unresolved effects; when completing a terminal transaction. For live model streaming, tokens or partial tool argument fragments MAY be buffered or retained as observations, but **may never be replayed as executable tool intents**. Recovery restarts an uncommitted model request rather than assuming its stream completed.

**Minimum checkpoint fields:** `run_id`, `session_id`, trusted principal/tenant binding, DOC-005 state and reason, journal offset, last authoritative public event sequence, run version/fence, policy/config/tool/provider fingerprint, context build/reducer schema versions, immutable refs to committed conversation messages and artifacts, active/pending tool attempt IDs, durable approvals, command dedupe records, outstanding steering sequence, recovery prerequisites. Avoid storing live Python coroutines, open sockets, container PIDs or secret material as recoverable state.

**Validity check:** checkpoint digest and schema version match; journal tail from checkpoint offset replays cleanly; referenced payloads remain available; principal and policy may be reauthorized; no unresolved unknown side effects are silently treated as settled. Checkpoint corruption => search for an earlier valid checkpoint and replay complete suffix if available; otherwise fail recovery explicitly while preserving evidence.

## 7. Lease, fencing, and concurrent ownership

- One active durable executor holds the run lease. `subscribe()` and `get_run()` do not require and cannot acquire that lease.
- `resume(run_id, request_id)` is permitted only from persisted `SUSPENDED` and after caller authorization and successful **atomic** lease acquisition. Recovery progresses to `RECOVERING` according to DOC-005.
- `fencing_epoch` increments monotonically on each ownership transfer. Durable journal mutation rejects writes with stale epochs even if old worker processes are still running. Lease expiry alone does not cancel external calls.
- Lease renewal uses a backend-supported conditional compare-and-set operation. Lease acquisition/renewal clocks and expiries must be evaluated consistently by the storage coordinator; no uncoordinated worker wall clocks.
- If lease is lost, old executor MUST stop new dispatch, halt where safe and reject its own commits. External services that support fence tokens SHOULD validate them; services without such support cannot be made physically exactly-once via journaling alone.
- Single-node SQLite WAL adapter: enforce run-level epochs/transactions in one shared DB; **do not** advertise safe multi-host split-brain protection merely because WAL is enabled. A multi-host deployment needs a stronger shared coordination authority.
- Simultaneous resume requests: at most one acquires ownership; others receive a typed conflict or the deduplicated receipt for the same scoped `request_id`.

## 8. Recovery decision procedure

On restart or authorized `resume`:

1. Authenticate principal/tenant, validate run exists and is `SUSPENDED` for public resume; system restart recovery may first detect an abandoned active lease and **durably park** it as `SUSPENDED` under privileged recovery control.
2. Acquire a fenced ownership epoch atomically and record entry to `RECOVERING`.
3. Validate immutable run config and checkpoint; replay committed journal suffix and reducer state.
4. Enumerate tool attempts without definitive persisted outcome; classify each using DOC-010 effect class, external idempotency support, and adapter reconciliation capabilities.
5. Reauthorize current actor/policy, confirm approval expiry and resource/tenant scope; stale approval returns to wait or denial, never implies grant.
6. If safe and no unknown effect, return to `PREPARING` (or `WAITING_APPROVAL` for still-live approval); otherwise persist `SUSPENDED` with `EFFECT_UNCERTAIN` and precise recovery prerequisites, or `FAILED` if no safe viable continuation.
7. Record `run_resumed` **only for a successful fenced resume**; subscribers may replay that committed event later. If a resume cannot proceed, do not emit success.

| Crash/uncertainty window | Persisted evidence | Permitted behavior |
|---|---|---|
| Before run-creation commit | None | Start may be retried using same `request_id`; check dedupe registry |
| After creation, before model request | Run header | Resume by safe model request after recovery |
| During partial model stream | Partial observations, no settled tool call | Discard/invalidate incomplete proposal; retry model request according to limits |
| After authorized intent, before confirmed dispatch | Intent present | Inspect adapter/remote state; treat ambiguous unsafe effect as uncertain |
| After remote dispatch, before outcome | Intent, no result | `UNCERTAIN`, reconcile; never blind repeat non-idempotent action |
| After outcome recorded, before checkpoint/event | Outcome in journal | Rebuild state, append missing events once; never reexecute |
| After checkpoint/event commit, before publish | Fully committed | Replay identical event IDs and sequences |
| During durable approval wait | Durable pending approval | Revalidate expiry, scope, digest, policy version; wait/re-request/deny |
| After lease loss | Old epoch | Reject stale writes and cease new tool dispatch |
| During cancellation | Cancellation intent + attempts | Finish known effects; park or fail if effect ambiguity remains |

**Reconciliation outcomes:** `CONFIRMED_SUCCESS`, `CONFIRMED_NO_EFFECT`, `CONFIRMED_FAILURE`, `UNRESOLVED`; all carry evidence references, actor/time, policy scope and adapter source. `UNRESOLVED` cannot authorize retry. Trusted operator resolution is an audited decision and should normally require stricter approval for financial/destructive actions; it cannot rewrite history to claim an observed outcome that was not observed.

## 9. Public event protocol and delivery

DOC-006 is authoritative for the exact **snake_case** public names: `run_started`, `run_state_changed`, `model_step_started`, `model_delta`, `model_step_finished`, `tool_preflight`, `approval_requested`, `approval_resolved`, `tool_started`, `tool_progress`, `tool_finished`, `checkpoint_committed`, `run_suspended`, `run_resumed`, `run_finished`, `capability_fallback`. `stream_gap` is a **subscription control frame**, not a persisted `AgentEvent`; old dotted strings (e.g., `tool.intent_recorded`) are internal journal vocabulary only.

**Envelope:** `schema_version` (major.minor), stable `event_id`, `run_id`, monotonic per-run `sequence`, UTC timestamp, type and typed redacted payload; nullable `session_id`, `correlation_id`, `causation_id`. Public events retain a stable immutable canonical projection for each authorized audience; redaction may yield audience-specific views but MUST NOT modify the authoritative event ID, sequence, type or terminal semantics.

**Public replay contract:** `subscribe(run_id, principal=..., after_sequence=N)` returns available **persisted** authoritative events with `sequence > N` in per-run order, then live events. Delivery is **at least once**, not exactly once; duplicates keep same ID/sequence. An authorized `get_run()` returns the authoritative run snapshot with `last_sequence`. Unknown major event schema versions must fail negotiation; new optional payload fields in same major may be ignored. Strict ordering between independent run IDs is not guaranteed.

**Transient events:** `model_delta` and `tool_progress` are candidate lossy, high-volume observations. To avoid replay holes, choose one of two modes explicitly per run: (A) **persisted** deltas/progress get committed ordinary public sequence numbers; or (B) **live-only supplemental frames** are unsequenced, not journal events, and never consume durable `sequence`. A mixed policy must not emit a sequenced live-only event then leave a permanent silent hole. DOC-006 currently lists delta/progress as public event candidates; this choice must be approved in its API registry before freeze. Required state/tool/approval/terminal events are always persisted in DURABLE.

**Subscription frames:** transport distinguishes authoritative `AgentEvent` from `stream_gap` and optional live-only supplement. DOC-006's `AsyncIterator[AgentEvent]` sketch is insufficient if it emits `stream_gap`; amend it to `AsyncIterator[SubscriptionFrame]` or clearly return a typed subscription exception. **Proposed:** a tagged `SubscriptionFrame` union with `event`, `gap` and `supplement` variants; this is a pending API-level reconciliation, not yet approved.

## 10. Event retention, gap signaling and snapshots

Define `retention_policy_id`, public event floor `earliest_available_sequence`, expiry window, max volume and legal hold per tenant/run. Keep authoritative terminal, security, and effect audit facts for a separately governed audit retention window. Compaction must not erase unresolved intent/attempt evidence or approval records required for safe recovery. Deleting raw model deltas need not delete durable causal history.

- If `after_sequence` precedes the replayable floor and the missing range is not reconstructible, return an explicit `stream_gap(requested_after, earliest_available, snapshot_sequence)` **before** subsequent events. Do not silently deliver a suffix as if complete.
- `after_sequence` beyond current `last_sequence` is invalid input (unless a documented wait-for-future facility is later approved); return a typed cursor error.
- Cursor equals latest committed sequence: wait for future events or finish when authorized subscription semantics dictate; never manufacture an event.
- Snapshot metadata must include `last_sequence`, checkpoint digest/ref, journal epoch, and retention floor so callers can resynchronize.
- A subscriber may use `get_run()` and continue from a new `after_sequence`; a snapshot reflects final result and unresolved attempt IDs but does **not** regenerate the original discarded detailed events.
- Legal hold, tenant deletion/export, and encryption-key disposal follow the governing organization policy; do not promise indefinite retention or that an append-only database is exempt from privacy erasure rules.

**Backpressure:** finite subscriber queue; slow readers trigger explicit disconnect/gap requiring resubscription. Subscriber drop does not stop run unless explicitly configured `disconnect_behavior=cancel_on_owner_disconnect` and authenticated as the owner connection, with cancellation still following DOC-005. Subscriber authorization is rechecked on connection and at policy-defined renewal boundaries. Avoid sending unredacted historical events after permission revocation.

## 11. Commands, approvals, steering and idempotency

`start`, `cancel`, `resume`, `steer`, `resolve_approval` are independently authenticated and authorizable commands. For durable commands, accepted receipts are journaled with a caller-scoped `request_id` before success is acknowledged. Repeated commands with the same identity produce the original disposition; using the same `request_id` with different canonical arguments returns conflict. `get_run` and `subscribe` are read-only and never mutate execution ownership.

Cancellation closes further effectful dispatch (including new replay attempts). `cancel()` acceptance is not terminal completion; reconcile known/unknown attempts and eventually `CANCELLED`, or `SUSPENDED`/`FAILED` if ambiguous per DOC-005. Steering becomes effective at the **next context-assembly boundary** and must not retroactively modify a dispatched tool operation. Approvals bind resource, canonical argument digest, principal, tenant, policy version, expiry and exact tool call; never reuse as a wildcard grant. On replay a recorded approval decision is evidence of a past decision, not proof that present authorization still holds.

## 12. Sessions, forks and branching

Session branches use stable branch identity, `parent_run_id`, `parent_sequence` and immutable ancestry links. A fork creates a **new run**, never rewrites the ancestor's journal or changes the terminal status of the ancestor. A branch imports a clearly declared subset of conversation/artifact/context references and enforces current tenant permissions. It does not inherit active tool leases, unresolved side-effect ownership, authorization grants or secret scopes by default. Historical events remain attributable to their original run IDs. Never treat a branch as rolling back an external operation.

Fork protocol needs its own command API or extension contract if part of baseline v1; DOC-006 presently has no public fork command, so session forking remains **proposed future/extension behavior**, not an approved public API.

## 13. Infrastructure adapter requirements and SQLite baseline

A `RunJournal` adapter must offer logical atomic conditional append, contiguous public-sequence allocation, durable fsync/commit semantics, idempotency receipts, point reads, range scans, snapshot checkpoint records and a fencing lease primitive. It should support backup, integrity checks, schema migrations, retention enforcement and access policy hooks. Large payloads may be stored via an `ArtifactStore` and referenced by immutable digest, subject to cross-store consistency/recovery checks.

**SQLite WAL as first local durable adapter (proposal):** one transaction for conditional mutations; strict unique keys `(run_id, sequence)`, `(run_id, event_id)`, `(run_id, tool_attempt_id)`, `(run_id, command_type, caller_scope, request_id)` and at most one terminal event; transactional lease epoch and version checks; WAL enabled for readers during writer activity. SQLite WAL alone does not confer distributed lock safety, encryption, secure artifact storage or geographic failover. Use a separate distributed coordination/DB adapter if multi-host active writers are supported.

JSONL is an optional readable diagnostic export or append-only lightweight session log; **plain JSONL does not satisfy** atomic multi-record/lease/fencing guarantees required for DURABLE unless a supporting transactional coordination design is specified and verified.

## 14. Errors, recovery status and observability

| Condition | Caller-visible behavior | Required evidence |
|---|---|---|
| No journal on durable config | Reject before start | Typed config error |
| Journal commit fails before effect | Fail closed, no new dispatch | Commit failure, unmodified committed state |
| Durable ownership conflict | Reject/wait with typed lease conflict | Current epoch/owner metadata (redacted) |
| Unknown remote effect | Park as `SUSPENDED` or settle `FAILED` | Attempt ID, `EFFECT_UNCERTAIN`, reconciliation prerequisites |
| Unsupported checkpoint schema | Reject recovery / migration required | Schema mismatch and last valid position |
| Missing artifact referenced by checkpoint | Reject unsafe recovery | Integrity and reference failure |
| Expired approval | Reauthorize / re-request / deny | Approval ID, deadline and policy version |
| Event replay cursor expired | `stream_gap` control + snapshot path | Retention floor and last sequence |
| Duplicate command with same request ID | Return original disposition | Durable dedupe record |
| Conflicting command payload for existing ID | Typed conflict | Request digest mismatch |
| Unauthorized event access | Deny (do not leak tenant existence) | Security audit metadata |

Metrics to define: checkpoint/commit latency, journal failures, lease conflicts, replay lag, gap rate, unresolved attempt age, recovery attempts and outcomes, duplicate delivery rate, privacy policy violations. Metrics and traces must avoid raw sensitive payloads. No throughput or recovery SLA is claimed until measured.

## 15. Design-level acceptance matrix (not executed)

| ID | Test scenario | Required design outcome |
|---|---|---|
| DR-01 | `DURABLE` without journal | Start rejects; no model/tool dispatch |
| DR-02 | Crash before run creation commits | Same start request dedupes or creates once |
| DR-03 | Crash during model stream with partial tool JSON | Partial tool proposal never executes |
| DR-04 | Crash after tool intent before dispatch acknowledgment | Conservatively reconcile if effect ambiguity exists |
| DR-05 | Crash after remote side effect before result record | `UNCERTAIN`, no blind unsafe retry |
| DR-06 | Crash after result record before checkpoint | Replay reconstructs result without executing again |
| DR-07 | Crash after commit before subscriber notification | Event delivered on replay with identical ID and sequence |
| DR-08 | Concurrent workers try resume | Only one valid fence/lease; loser cannot commit |
| DR-09 | Lease expires while old worker still alive | Stale writes rejected, no fresh old-worker dispatch |
| DR-10 | Approval expires during suspended wait | Reauthorization/reapproval required |
| DR-11 | Cancel while effect uncertain | No false `CANCELLED` confirmation; preserve uncertainty |
| DR-12 | Attempt to commit second terminal event | Rejected, original final status preserved |
| DR-13 | Retention creates replay cursor gap | Explicit gap frame and snapshot recovery path |
| DR-14 | Subscriber reconnects after duplicate delivery | Stable event ID/sequence, idempotent consumption |
| DR-15 | Unauthorized cross-tenant `subscribe` | Denied without exposing existence/data |
| DR-16 | Corrupted checkpoint with intact journal | Rebuild from earlier valid checkpoint where possible |
| DR-17 | Corrupted/incomplete journal suffix | Fail recovery explicitly; no guessed state |
| DR-18 | Replay unsupported major schema | Typed compatibility/migration failure |
| DR-19 | Duplicate `resume` request ID | Same command receipt; no second recovery owner |
| DR-20 | Fork from an ancestor after external effect | New run; historical effect not undone/copied as active |
| DR-21 | Transient delta is live-only | No public sequence consumed; no replay hole |
| DR-22 | Durable journal goes down before new effect | New effect denied; no silent ephemeral downgrade |
| DR-23 | Snapshot redacted for lesser authorized principal | No secret leakage; immutable event metadata retained |
| DR-24 | SQLite WAL single-host concurrent readers | Ordered committed state; no claim of distributed fencing |

## 16. Design decisions proposed for approval

| ID | Decision | Rationale / tradeoff |
|---|---|---|
| D007-01 | Single per-run authoritative transactional journal | Reliable recovery, stronger adapter obligations |
| D007-02 | CAS run version + fenced execution epoch | Excludes stale executor writes; not remote effect exactly-once |
| D007-03 | Separate journal offsets from public event sequence | Safe internal bookkeeping and compact public replay |
| D007-04 | Intent committed before effectful dispatch | Enables reconciliation after crash |
| D007-05 | Reconciliation rather than unsafe automatic replay | Favors safety over liveness |
| D007-06 | Snapshot is derived/cache with digest and version | Avoids dual sources of truth |
| D007-07 | At-least-once durable event delivery | Replayable without exactly-once transport claim |
| D007-08 | Explicit cursor-gap frame and retention manifest | No silent data loss |
| D007-09 | No durable recovery from raw JSONL alone | Avoids false atomicity/fencing promises |
| D007-10 | New run identity for branch/fork | Maintains immutable execution provenance |

## 17. Cross-document traceability and remaining decisions

| Document | This document's required alignment |
|---|---|
| DOC-002 PRD | Durable acceptance requirements, no silent fallback, effect reconciliation, event replay and retention |
| DOC-003 Architecture | Journal contract vs optional adapter, SQLite locality and security boundary |
| DOC-005 Kernel Design | Exactly 13 canonical states, terminal exactly-once *record* not effect, durable `SUSPENDED` |
| DOC-006 Public API | `resume(request_id)` vs `subscribe(after_sequence)`; public event registry; `SubscriptionFrame` conflict flagged |
| DOC-008 Context | Persist canonical messages and validated context references; partial streams not executable |
| DOC-010 Tool Execution | Attempt outcome/effect classification, dedupe and reconciliation |
| DOC-011 Security | Principal/tenant binding, policy revalidation, approval expiry, authorized replay |
| DOC-013 Persistence | Journal atomicity/lease/fence, artifacts, retention, memory separation |
| DOC-015 Evals | Fault-injection DR-01..DR-24, recovery test cases |
| DOC-016 Observability | Recovery and replay measurements without sensitive payloads |
| DOC-020 Compatibility | Journal migrations, schema versions, cursor/event contract evolution |

## Additional operational invariants

- Public subscription proposes `CursorGapFrame` rather than a thrown cursor-gap exception; `subscribe()` is observational, `resume()` is executable.
- Authoritative events are emitted to subscribers only after journal commit, with one monotonic per-run sequence. Transient text deltas/progress are live-only by default and must never be used as durability evidence.
- Durable model request preflight records `attempt_id`, context-manifest digest, authorization/config version and intent before external provider dispatch.
- A worker that acquires an expired lease must validate fencing epoch before any further authoritative append. Ambiguous external effects suspend in reconciliation rather than being repeated.

## Pinned configuration and reproducible recovery

Before first model dispatch or side-effecting tool action, the run stores the immutable validated `EffectiveConfig`, its canonical digest, configuration digest, resolved capability/version manifest, policy-decision references, and content-addressed prompt/context references when required. The journal and config snapshot together explain **what executed and under which settings**.

On recovery, compare pinned adapter capabilities and grants with the resumed execution environment. If unavailable or revoked, suspend with a typed incompatibility/authorization error rather than substituting a different profile. Configuration snapshot identity alone does not guarantee deterministic model output or exactly-once external effects; preserve original journal fencing, intent-before-dispatch, and unknown-outcome reconciliation.

## Configuration pinning and external-effect uncertainty

Every durable run references an immutable, redacted `EffectiveConfig` digest plus versioned provider/capability descriptors. Suspension and recovery preserve this pin. Reauthorization on resume uses current policy without rewriting the run snapshot. The journal must distinguish tool intent, dispatched attempt, confirmed result and UNKNOWN/UNCERTAIN outcome. A crash after external dispatch and before result commit must never be converted into a confirmed failure or blindly retried. Reconciliation requires authoritative external evidence or a manual decision. Leases/fencing prevent split-writer execution; idempotency keys are stable across attempted recovery.
