# Feature Implementation Plan

**Document ID:** DOC-019  
**Version:** 0.1.0  
**Status:** Draft for review — not approved  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Working method

Use small end-to-end slices, unit tests before broad features, and explicit contract review. Each work item has module targets, type/schema changes, test evidence and a rollback path. Original implementation plan referenced by legacy docs was not supplied; this is a new proposed plan, not its transcription.

## 2. Slice 01: baseline audit

Inspect current source tree and tests; map FEAT-01–FEAT-12 onto real modules; document schema and event compatibility; capture reproducible benchmark baseline. Exit: inventory and regression tests, not simply a PRD status check.

## 3. Slice 02: core contracts

Implement/run ID, content blocks, provider stream normalization, typed events, tool/Policy/Context protocols and RunPolicy; remove imports of domain tools. Exit: `pip install core` and no-tool smoke test offline.

## 4. Slice 03: run state

Implement monotonic sequence, explicit step states, transition validation, cancellation propagation and approval suspension. Exit: golden traces including abnormal shutdown and concurrent tool calls.

## 5. Slice 04: policy and execution

Implement capability-scoped identity, canonical tool effects, approval digests and executor adapters. Treat host process executor as trusted-only. Exit: path/trust adversarial tests, sandbox-deny contract tests.

## 6. Slice 05: journal and checkpoint

Implement append-only journal, versioned snapshots, concurrency guard/lease and recovery logic. Exit: fault-injection test with external mock API confirms uncertain effect is not blindly re-issued.

## 7. Slice 06: optional service extraction

Package filesystem, Git, context, artifact storage, MCP and skills as opt-in extensions. Exit: zero domain tools and app-specific manifests coexist, no global registry leak.

## 8. Slice 07: application proofs

Create minimal, RAG, coding and workflow example tests using one core. Record evidence, provenance, permissions and user-facing states. Exit: each example passes its own threat and integration assertions.

## 9. Slice 08: evaluation and release

Create test/eval runners, result schema, reproducible paired comparisons, telemetry and version compatibility checks. Exit: release checklist references all required artifacts and no unverified SLA claims.

## 10. Dependency and definition of done

All slices require type checks/lint, offline mock tests, appropriate integration/security tests, docs updates, changelog/migration note if public contracts changed, and no unreviewed broadened privileges. A code file count or performance microbenchmark alone is never DoD.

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
