> **Documentation design milestone v0.7.0** — DOC-008 Context and Message Model finalized as a design-complete draft, pending approval. No implementation, packages/ or examples/ directories.

# Universal Agent Harness — Architecture & Design Documentation

**Documentation baseline:** v0.2.0 (proposed, pending approval)  
**Development status:** Design only. Implementation on hold.

Start with [PRODUCT_ARCHITECTURE_OVERVIEW.md](docs/PRODUCT_ARCHITECTURE_OVERVIEW.md), followed by [DOCUMENTATION_MASTER_INDEX.md](docs/DOCUMENTATION_MASTER_INDEX.md).

This ZIP intentionally contains **no `packages/` or `examples/` directories**. Package names in the design describe future logical deliverables, not present implementation folders.

- `agent-harness-core`: Universal Agent Kernel and stable runtime contracts.
- `agent-harness-extensions`: optional platform services and infrastructure adapters.
- `agent-harness-evals`: quality, security testing, comparative evaluations, and optimization.

The existing 20 design documents are preserved with the legacy source documents and review notes. They remain **draft specifications**; source code and tests were not reviewed.


## Latest design deliverable

The architecture remains documentation-only. The newest review draft is [`docs/02-kernel/KERNEL_ARCHITECTURE_AND_BOUNDARIES.md`](docs/02-kernel/KERNEL_ARCHITECTURE_AND_BOUNDARIES.md). The archive intentionally includes **no `packages/` or `examples/` directories**.


## Design-only v0.5.0 update

DOC-005 lifecycle and state machine has been rewritten for design review, with canonical transitions and failure/recovery invariants. Cross-document notes and the review report describe alignment; not yet approved or implemented. No `packages/`, `examples/`, or source code are included.


**Latest milestone:** DOC-006 public API contracts reconciled with DOC-005 v0.4.0; documentation-only, pending sign-off. No `packages/` or `examples/` directories.


## Design v0.6.0 update

DOC-007 Run State, Event Model and Durable Recovery is expanded into a design-complete candidate. See `docs/reviews/DOC007_DURABLE_RECOVERY_RECONCILIATION_v0.6.0.md` for outstanding API and recovery-transition decisions. No implementation exists in this package.
