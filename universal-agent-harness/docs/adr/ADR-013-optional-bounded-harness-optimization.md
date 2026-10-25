# ADR-013 — Optional, Bounded Harness Optimization
**Status:** Accepted as design default · 2026-10-25

## Decision
Harness²-inspired optimization belongs in `agent-harness-evals`, is disabled by default, and can modify only explicitly authorized profile fields. Production promotion requires conformance and regression gates. It cannot modify kernel enforcement or active durable runs.

## Consequences
The kernel remains independent; optimization costs are explicit; experiments require isolation, reproducible manifests and rollback.
