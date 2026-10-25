# Architecture Decisions and ADR Governance

**Document ID:** DOC-004  
**Version:** 0.1.0  
**Status:** Draft for review — not approved  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Decision authority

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
| P-ADR-008 | Apps own tool context and capability profile | Proposed | DOC-009 |
| P-ADR-009 | Provider adapters expose feature capabilities explicitly | Proposed | DOC-006 |
| P-ADR-010 | Evals never self-promote changes into production | Proposed | DOC-015 |

## 3. ADR file template

```markdown
# ADR-XXXX — Short title
Status: Proposed | Accepted | Rejected | Superseded
Date: YYYY-MM-DD
Decision owner: TBD
Context: ...
Decision: ...
Alternatives: ...
Consequences: ...
Security impact: ...
Validation: ...
Supersedes: ...
```
Number ADRs only after reconciling the preexisting nineteen files.

## 4. Decision procedure

Create proposal; identify affected documents/interfaces; record two credible alternatives; review threat model and migrations; obtain explicit approval; update master index and implementation plan; add a contract test where applicable. Approval is never inferred from a generated draft.

## 5. Open conflicts

Original PRD forbids nearly all third-party dependencies while proposing `httpx`, Pydantic and provider integrations. Decide exactly which third-party libraries are allowed. Original architecture calls host subprocesses a sandbox: rename to ProcessExecutor unless a genuine isolation boundary is installed.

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
