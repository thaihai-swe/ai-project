# Architecture Decisions and ADR Governance

**Document ID:** DOC-004 
**Status:** Design baseline — implementation pending 
**Date:** 2026-10-25 
**Product:** Universal Agent Harness (`agent-harness`) 
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Decision authority

This register contains historical design proposals, not current accepted ADRs. The numbered `docs/adr/ADR-001`–`ADR-014` files are the current decision records. This document does not supersede them.

This register contains proposed decisions for review. Legacy documents mention nineteen ADRs but their text was not supplied; those identifiers, outcomes and rationale are **unknown** and must not be invented or overwritten.

## 2. Proposed decision register

| Proposal | Decision | Status | Affects |
|---|---|---|---|
| P-ADR-001 | Pure async Python kernel with no mandatory high-level orchestration framework | Proposed | DOC-005 |
| P-ADR-002 | Three packages; dependencies point into core | Proposed | DOC-003 |
| P-ADR-003 | Zero built-in domain tools | Proposed | DOC-006,009 |
| P-ADR-004 | Append-only execution history separate from context view | Proposed | DOC-007,008 |
| P-ADR-005 | Authorization uses principal/resource/action capability context | Proposed | DOC-011 |
| P-ADR-006 | Process groups are lifecycle tooling, not isolation | Proposed | DOC-012 |
| P-ADR-007 | Side-effect recovery uses idempotency or explicit reconciliation | Proposed | DOC-010 |
| P-ADR-008 | Apps own tool context and capability configuration | Proposed | DOC-009 |
| P-ADR-009 | Provider adapters expose feature capabilities explicitly | Proposed | DOC-006 |
| P-ADR-010 | Evals never self-promote changes into production | Proposed | DOC-015 |

## 3. ADR file template

```markdown
# ADR-XXXX — Short title
Status: Proposed | Accepted | Rejected | Superseded
Date: YYYY-MM-DD
Decision owner: [named accountable reviewer; required before acceptance]
Context: ...
Decision: ...
Alternatives: ...
Consequences: ...
Security impact: ...
Validation: ...
Supersedes: ...
```
Use the numbered ADR records already present; do not invent historical decisions.

## 4. Decision procedure

Create proposal; identify affected documents/interfaces; record two credible alternatives; review threat model and migrations; obtain explicit approval; update the documentation index and affected design documents; add a contract test where applicable. Approval is never inferred from a generated draft.

## 5. Open conflicts

Original PRD forbids nearly all third-party dependencies while proposing `httpx`, Pydantic and provider integrations. Decide exactly which third-party libraries are allowed. Original architecture calls host subprocesses a sandbox: rename to ProcessExecutor unless a genuine isolation boundary is installed.
