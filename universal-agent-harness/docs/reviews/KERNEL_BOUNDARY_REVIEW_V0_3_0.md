# Kernel Boundary Design Review — v0.3.0 Draft

**Status:** Proposed; user review required. **Date:** 2026-10-25.

## Added
- Kernel architecture/responsibility supplement, one responsibility matrix, two diagrams, ten candidate decisions, twelve design acceptance gates, and eight open questions.
- Cross-references in DOC-003, DOC-005, DOC-006, the product overview and master index.

## Maintained
- 20 primary document catalog; original three legacy specifications unchanged.
- Core/extension/evals dependency rule, zero mandatory domain tools, and documentation-only scope.
- Existing 0.2.0 API and lifecycle text unchanged except append-only cross-reference notes.

## Decisions requiring approval
1. Exact mandatory authorization default and the safety/policy port contract.
2. Ephemeral versus durable profiles and suspension behavior.
3. RunHandle, event subscription/replay, and cancellation semantics.
4. Tool effects and ambiguous retry handling.
5. Session branching ownership and deployment trust assumptions.

## Review order
Review kernel boundary supplement first, then update DOC-003 and DOC-005, reconcile DOC-006/007, and subsequently DOC-010/011. Register accepted outcomes in formal ADRs only after review. No implementation commenced.
