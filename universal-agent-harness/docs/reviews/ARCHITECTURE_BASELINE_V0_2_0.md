# Architecture Baseline v0.2.0 — Change and Decision Ledger

**Date:** 2026-10-25  
**Status:** Proposed baseline; awaiting owner approval and code verification  
**Inputs:** DOC-002, DOC-003, DOC-006 and `REVIEW_DOC_002_003_006.md` (CR-01–CR-12). Existing legacy documents preserved unchanged.

## Applied specification updates

| Review IDs | Documents updated | Resolution recorded |
|---|---|---|
| CR-01, CR-11 | DOC-002, 005, 007 | Ephemeral/durable profiles; commit-order, recovery and expiry semantics |
| CR-02, CR-07 | DOC-002, 003, 006, 011 | Core policy gate, trusted identity, fail-closed execution, tenant/provenance rules |
| CR-03, CR-08 | DOC-003, 005, 010 | Separate import direction from runtime calls; kernel dispatch vs adapter execution |
| CR-04, CR-06 | DOC-006, DOC-002 | Typed construction sketches, capabilities, run/resume/cancel signatures |
| CR-05, CR-09 | DOC-005, 006, 007 | Cancellation races, event cursors, compatibility/error taxonomy |
| CR-10 | DOC-002 | Legacy FEAT-01–FEAT-12 mapping with verification status |
| CR-12 | All future revisions | Source lineage retained in this draft; centralization still proposed |

## Working defaults proposed for approval

1. **AD-01:** Default to ephemeral. Durable must be explicitly selected and configured with a journal.
2. **AD-02:** Non-bypassable policy gate for all tool calls. Missing policy fails closed for effectful/sensitive tools; restrictive built-in policy may allow explicitly classified pure tools.
3. **AD-03:** Public `run()` streams events and `resume()` streams durable replay; optional run handles may be added later. Cancellation returns typed request disposition.
4. **AD-04:** v0.x uses schema-versioned event envelopes; breaking major changes require migration notes and fixture tests. Detailed deprecation windows remain DOC-020 work.
5. **AD-05:** SQLite WAL is proposed as first durable journal adapter; exact backend selection and compatibility testing require engineering validation.

## Outstanding approval and implementation gates

- [ ] Product owner approves AD-01–AD-05 and normative document status.
- [ ] API working group confirms exact class signatures and optional `RunHandle` design.
- [ ] Security review approves builtin restrictive policy and tenant boundary requirements.
- [ ] Engineer verifies crash-ordering guarantees against implementation and storage semantics.
- [ ] Conformance fixtures for event streams, cancellation and provider capabilities are implemented.
- [ ] The nineteen referenced preexisting ADR files are supplied/reconciled; no ADR IDs invented.

**No code changes or runtime verification were performed.** This document records a coherent proposed specification rather than an approved, tested implementation.
