# Evaluation and Test Strategy

**Document ID:** DOC-015  
**Version:** 0.1.0  
**Status:** Design baseline — implementation pending  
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

## Unified evaluation and optional optimization

`agent-harness-evals` contains one evaluation infrastructure: deterministic mock fixtures, isolated runners, grading oracles, paired experiments, regression matrices, budgets and reports. Harness optimization is an **optional client of the same runner**, not another evaluation engine.

An optimization experiment proposes changes only to authorized developer configuration fields (prompt guidance, skill selection, etc.), probes fixed representative tasks under controlled conditions, compares correctness/safety/cost/latency, composes an improved candidate, runs held-out regression tests and records evidence/lessons. No optimizer-managed production adoption; no relaxation of security controls; no mutation of active run snapshots. When disabled, all ordinary tests and comparisons still work. Every lesson stores domain, source experiment, validity and expiration, and is not treated as authoritative runtime instruction.

## Direct-configuration conformance and optional improvement

Evaluations accept explicit `HarnessConfig` variants, not managed agent profiles. Shared fixtures test a core-only runtime, optional capabilities toggled on/off, deterministic configuration resolution, plugin activation rollback, negative authorization paths, model/provider capability mismatches, and durable crash windows. Optional optimization proposes bounded configuration differences; the existing evaluation runner scores held-out correctness, safety, cost and latency. The optimizer cannot deploy candidates or expand security boundaries; only the host application can adopt a validated recommendation.


## Contract-first conformance inventory (UAH-ENH-09)

The first evaluator milestone MUST cover provider capability negotiation and unsupported features; model/tool input schemas; authorization denial, approval invalidation and tenant isolation; typed authoritative/supplement/gap delivery; cancellation and bounded limits; configuration diagnostics; startup/close cleanup; and crash windows for the initial SQLite WAL topology. Each stable protocol needs at least one positive fixture and one negative/failure fixture, independent of quality benchmarks. Contract conformance is distinct from LLM-task quality.

Harness configuration optimization (UAH-ENH-10) is P2: use the **existing** evaluator to compare immutable developer-owned `HarnessConfig` variants, never publish/activate candidates, never broaden policy ceilings, and never become a dependency of core-only installation. Do not begin automatic optimization before stable golden fixtures and metrics definitions are available.
