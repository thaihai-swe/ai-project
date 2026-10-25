# DOC-019 — Implementation Plan and Verification Work Breakdown
**Version:** v0.8.0 design | **Status:** Proposed; no implementation started by this release

## Work item template
Each work item shall declare `ID`, requirement IDs, contract/ADR refs, dependencies, owner, acceptance scenarios, security implications and verification evidence. File paths and classes below are conceptual; no repository implementation is prescribed.

## Design-to-work breakdown
| Workstream | Responsibilities | Prerequisites | Tests that must exist before completion |
|---|---|---|---|
| WI-01 Contract models | identities, run policy, events, content blocks | DOC-005–008 approved | roundtrip and schema-version tests |
| WI-02 Provider adapters | streaming, capability checks, cancellation | WI-01 | partial stream, unsupported capability, retry classification |
| WI-03 Core loop | all legal state transitions, limits, cancellation | WI-01–02 | state matrix, out-of-order controls, terminal uniqueness |
| WI-04 Authorization | scope validation, policy decision, approval broker | WI-03, DOC-011 | fail closed, privilege escalation, expiry |
| WI-05 Tool engine | dispatch barriers, idempotency, effect classification | WI-04 | duplicate tool call, uncertain side effects, race tests |
| WI-06 Journal | append transaction, checkpoints, lease fencing, replay | WI-03, DOC-007 | crash matrix, stale epoch rejection, cursor gap |
| WI-07 Context | projection, budgets, trust, provenance, offload | WI-01, DOC-008 | omission/overflow/injection and source-integrity tests |
| WI-08 Extensions | registration, scope, lifecycle, plugin version checks | WI-01, DOC-009 | bad plugin rollback, independent application config |
| WI-09 Sandboxes | execution adapters and resource governance | WI-05, DOC-012 | escape prevention and kill behavior |
| WI-10 Operational controls | traces, events, errors, release/version policy | all above | SLO, retention, rollback and incident exercise |

## Common definition of done
- Normative design and ADRs approved; negative and positive tests are automated.
- Tests cover ephemeral and durable profiles where applicable.
- Authenticated caller identity and tenant scope cannot be supplied by the model or plugin.
- All emitted persistent events have commit order and schema version.
- Documentation, behavior, and failure modes are reviewed together.

## Delivery constraints
Do not infer engineering completion from documentation milestones. Existing PRD v0.1.0 claims require source/test verification. Avoid committing to fixed estimates until designs are signed.

## Cross-document and verification rules
- Normative lifecycle: DOC-005; public API: DOC-006; authoritative journal: DOC-007; messages and context: DOC-008.
- Kernel authorization occurs before any external tool invocation; reauthorization occurs after resume or security-context changes (DOC-011).
- Persistence of an intent does not prove its external side effect succeeded. Unknown results are reconciled or suspended, never blindly retried.
- All acceptance criteria in this library are **design specifications**, not evidence of passing implementation tests.
