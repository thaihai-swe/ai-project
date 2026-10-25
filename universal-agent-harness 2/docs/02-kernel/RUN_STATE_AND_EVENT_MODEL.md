# Run State, Events and Durable Recovery

**Document ID:** DOC-007  
**Version:** 0.2.0  
**Status:** Draft for review — not approved  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Terminology

A `Session` groups user interaction branches. A `Run` is one invocation with immutable identity and a terminal/suspend state. A `ModelStep` is one provider request/response. A `ToolAttempt` is a single invocation with persisted intent and outcome. A `Checkpoint` is a validated recovery boundary.

## 2. Event envelope

```json
{"schema_version":"1","event_id":"evt_...","run_id":"run_...","session_id":"ses_...","sequence":12,"type":"tool.intent_recorded","timestamp":"2026-10-25T00:00:00Z","correlation_id":"call_...","payload":{"tool":"payment_submit","argument_digest":"sha256:..."}}
```
Sensitive raw arguments are stored only under policy-controlled retention, never assumed safe for telemetry.

## 3. Authoritative transitions

Write `tool.intent_recorded` before dispatch. Record `attempt.started`, `attempt.completed` or `attempt.uncertain`. Emit `run.completed` only after all required tool outcomes and journal records settle. For an unknown external result, enter `REQUIRES_RECONCILIATION` instead of retrying blindly.

## 4. Crash and replay

The journal is append-only and checks sequence/order integrity. Replay reconstructs the state and latest checkpoint, then either resumes a safe step or asks the adapter to reconcile. Exactly-once physical side effects cannot be guaranteed for arbitrary external APIs; idempotency keys and result lookups are recommended when supported.

## 5. Branching

A fork records `parent_run_id`, `parent_sequence`, new branch ID and explicit context inheritance rules. Branches share immutable historical references but may not share writable tool state implicitly. Branching an external transaction does not roll it back.

## 6. Approval durability

Approval records include request ID, principal, exact resource/arguments digest, expiration, policy version and decision. Resuming an expired or mismatched approval requires a new decision.

## 7. Recovery test matrix

Crash before intent (safe replan); after intent/before dispatch (recover by status); after dispatch/before acknowledgment (reconcile); after outcome/before final event (replay without repeat); cancelled while waiting for approval (expire broker); concurrent workers compete (lease/fencing token).

## 8. v0.2.0 persistence ordering and replay invariants

Durable checkpoints include schema version, run ID, session ID, principal/tenant binding, monotonic sequence, active tool intent IDs, state, policy/configuration fingerprints and replay cursor. A journal supports atomic append of logical records, compare-and-set run version, and retrieval by sequence. SQLite WAL is a viable first adapter but not mandatory in core.

**Durable external-write order:** validate args -> authorize policy -> persist intended invocation with stable idempotency key -> dispatch -> persist observed outcome (or UNCERTAIN) -> persist new checkpoint and ordered events -> notify subscribers. A crash between dispatch and outcome is an unresolved effect, not proof of failure. Recovery queries reconciliation endpoints when available and otherwise requires an operator decision; it never blindly replays `UNSAFE` effects.

Event delivery is *at least once*, while journal ordering is authoritative. Reconnection uses `after_sequence` to stream events with strictly higher sequence numbers, and clients should deduplicate by event ID. Run states are reconstructable from journal records; effects in an uncertain state are preserved until explicit resolution.

Approval requests bind exact argument hash, resource, tenant, policy version and expiry. Resume reauthorizes the requesting principal and validates outstanding grants. If a journal or lease cannot be acquired, durable resume fails explicitly; it must not silently downgrade to ephemeral.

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
