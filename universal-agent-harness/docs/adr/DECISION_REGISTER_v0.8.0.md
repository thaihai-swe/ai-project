> HISTORICAL: superseded by DECISION_REGISTER_v1.0.0.md and ADR-001..010; retained for decision provenance.

# Architecture Decision Register — v0.8.0 Candidate
**Authority:** Design proposals only. None of these records implies implementation or stakeholder approval. Previously reported historical 19 ADR files were not present in the latest uploaded ZIP and are not reconstructed here.

| ID | Decision | Proposed resolution | Source anchors | Approval |
|---|---|---|---|---|
| CDR-001 | Subscription cursor gaps | `subscribe()` emits typed `CursorGapFrame`, never silently skips; resume execution remains a separate command | DOC-006 §11, DOC-007 §10 | Pending |
| CDR-002 | Transient event persistence | Commit authoritative lifecycle/tool/approval events; `model_delta` and `tool_progress` are live-only unless opted into separately governed recording | DOC-006 §10, DOC-007 §9 | Pending |
| CDR-003 | Canonical content contracts | Freeze discriminated typed blocks and versioned `AgentMessage`, `EvidenceRef`, `ContextProjection`; complete field list requires final API review | DOC-006 §7, DOC-008 §3/§8 | Pending |
| CDR-004 | Durable model dispatch | Atomically record context manifest, attempt ID, run state and outbox event before calling provider; no replay of uncommitted effects | DOC-007 §5, DOC-008 §11 | Pending |
| CDR-005 | External tool uncertainty | Commit intent before dispatch; UNCERTAIN requires reconciliation; no blind retry | DOC-007 §8, DOC-010 | Pending |
| CDR-006 | Tool security | Kernel is fail-closed enforcement point; policy implementations pluggable | DOC-006 §9, DOC-011 | Pending |
| CDR-007 | Ownership and SQLite | Single-process/single-host initial durable profile; single-writer/fenced lease and documented topology limits; distributed deployment deferred | DOC-007 §7/§13 | Pending |
| CDR-008 | Trust/provenance | Origin, trust level, tenant and data classification attached to evidence, not promoted into system instructions | DOC-008 §4/§8, DOC-011 | Pending |
| CDR-009 | Compatibility | SDK, event and journal schema versions separate with migration gates | DOC-020 | Pending |
| CDR-010 | Plugins and isolation | Explicit registration/capability grants; host process is not a sandbox | DOC-009, DOC-012 | Pending |

## Approval protocol
Record approver, decision date, rationale, alternatives, consequences, tests and superseding IDs for each item. Until then `Pending` is binding on design freeze; do not call these approved.
