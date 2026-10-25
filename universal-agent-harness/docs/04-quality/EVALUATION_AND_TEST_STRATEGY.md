# Evaluation and Test Strategy

**Document ID:** DOC-015  
**Version:** 0.1.0  
**Status:** Draft for review — not approved  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Evaluation layers

Unit tests use deterministic mock providers for state transitions; contract tests cover extension/provider/storage adapters; integration tests exercise actual isolated tools; end-to-end demonstrations cover RAG, coding and workflow use cases; adversarial tests exercise trust boundaries.

## 2. Experiment design

Use paired `(case_id, variant_id, provider, model, run_number, seed_if_supported)` comparisons with randomized or counterbalanced order. Keep datasets, prompts, tool manifests, budgets, artifacts and test oracles versioned. Infrastructure failure blocks a pair, rather than counting as a model failure.

## 3. Metrics

Report task success, grounded citation accuracy when applicable, unauthorized action rate, tool-argument validation failure, side-effect duplication, resume success, cancellation cleanup, p50/p95 end-to-end latency, provider tokens, cache-hit counts and total cost. No universal 97.5% tool accuracy is assumed.

## 4. Deterministic oracles

Prefer schema validation, file-system diff, unit test outcomes, retrieved citation-span matching, explicit policy decisions, journal invariants and external mock-service request counts over uncalibrated LLM-as-a-judge scores.

## 5. Harness optimization inspiration

A Harness²-inspired `propose -> probe -> compare -> review` experimental loop may vary app prompt/tool/skill/memory configuration. It MUST NOT auto-modify the kernel, relax security policy or deploy winning variants without human governance and reproducible evidence.

## 6. CI gates

Core offline tests and import boundaries on every commit; adapter contracts and injection suite on pull requests; expensive real-provider multi-arm suites periodically or per release, with credentials and cost limits. Archive machine-readable results and variance, not just headline gains.

## 7. Reference provenance

Existing PRD reports specific v0.1.0 timing and tool registry measurements. Treat those as historical self-reported figures pending independent reproduction. External Harness²/Pi design patterns are inspirations, not evidence that this SDK already implements them.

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
