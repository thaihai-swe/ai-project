# ADR-013 — Optional, Bounded Harness Optimization
**Status:** Accepted as design default · 2026-10-25

## Decision
Harness²-inspired optimization belongs in `agent-harness-evals`, is disabled by default, and can modify only explicitly authorized `HarnessConfig` fields. Configuration recommendations require conformance and regression gates; the embedding application exclusively owns any production adoption and rollback. It cannot modify kernel enforcement or active durable runs.

## Consequences
The kernel remains independent; optimization costs are explicit; experiments require isolation, reproducible manifests and application-owned rollback.
