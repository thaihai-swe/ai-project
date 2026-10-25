# Implementation Roadmap

**Document ID:** DOC-018  
**Version:** 0.1.0  
**Status:** Draft for review — not approved  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Phase sequencing

| Phase | Scope | Exit gate | Depends on |
|---|---|---|---|
| P0-A | Existing code audit & contracts | FEAT assertions verified; import boundary tests | legacy source/code availability |
| P0-B | Core runtime/state/events | deterministic golden traces | P0-A |
| P0-C | Safe tool execution and policy | deny/approve/sandbox tests | P0-B |
| P0-D | Durable run journal/recovery | crash/idempotency fault suite | P0-B/C |
| P1-A | Extract coding tools into extensions | bare-core and coding smoke tests | P0-C |
| P1-B | Context/provenance/artifacts | grounded RAG fixture | P0-D |
| P1-C | Application packs and MCP/skills | four independent app profiles | P1-A/B |
| P2-A | Evals/observability/operations | repeatable benchmark and traces | P1-C |
| P2-B | Config optimization experiments | approval-gated paired study | P2-A |

## 2. Existing implementation baseline

Legacy PRD v1.2.0 marks core loop, events, canonical messages, steering/abort, BaseTool, JSON repair, preliminary registry and mock provider as completed. This is reported status, not audited. Prioritize compatibility-preserving extraction where code exists.

## 3. Risk-first prioritization

Do not prioritize new tool count over crash safety and isolation. Policy enforcement, irreversible effect behavior and cross-app independence are release blockers. Optional plugin discovery and automatic harness refinement are not blockers for first kernel alpha.

## 4. Milestone evidence

Every phase requires a change list, test report, dependency graph, architecture decision log and demonstration trace. Benchmarks declare platform, Python/provider versions, workloads and raw distribution; missing evidence means the phase remains incomplete.

## 5. Decision gates

G0 approve requirements/boundaries; G1 core alpha; G2 durable/security beta; G3 integration candidate; G4 semver release. Only the product owner or nominated approver changes status from draft to approved.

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
