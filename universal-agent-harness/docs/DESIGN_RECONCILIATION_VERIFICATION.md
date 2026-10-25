# Documentation Reconciliation Verification

This repository remains **design/documentation only**. It has not been implemented or execution-tested.

## Canonical decisions

- DOC-006 is authoritative for `make_runtime(config: HarnessConfig)`, trusted `RunInput.principal`, and `subscribe(...) -> AsyncIterator[SubscriptionFrame]`.
- DOC-007 controls journal/replay; only authoritative `EventFrame` items own per-run event sequences. `GapFrame` requires snapshot/resubscribe; `SupplementFrame` is live-only.
- ADR-011 and DOC-011 use trusted platform defaults, optional organization restrictions, developer configuration and authorized run overrides; authorization ceilings still intersect.
- ADR-012/013 prohibit library-managed profile lifecycle/promotion. DOC-015 optimizer compares immutable developer configuration candidates and returns recommendations; application owns adoption.
- DOC-018 has structurally consistent phase rows in both roadmap tables. DOC-000 marks existing specifications Draft until formally approved.

## Remaining pre-implementation process

Formal architecture sign-off is a separate governance decision. Implementation correctness, rendered-diagram visual equivalence, security and runtime conformance require future evidence and have not been asserted here.
