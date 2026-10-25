# ADR-014 — Exclude Subagents from Universal Agent Harness

**Status:** Accepted as a product-scope decision (2026-10-25)  
**Decision:** Universal Agent Harness does not implement subagent spawning, parent-child runs, delegated agent execution, recursive agent coordination, subagent budgets, or subagent-specific permission attenuation.

## Rationale

The product focuses on a small, generic, developer-embedded execution kernel. An application may independently coordinate multiple harness runs, but agent-to-agent orchestration is application-owned and outside the SDK's product scope. Ordinary tool authorization, trusted principal propagation, approvals, and cancellation within a single run remain required.

## Consequences

- Remove the optional subagent subsystem from requirements, feature matrices, configuration, docs, work breakdown, acceptance gates, and diagrams.
- Reserve `FR-013` and `EXT-003` as retired identifiers; do not reuse them for unrelated functionality.
- Preserve Skills and MCP as independent optional capabilities.
- Do not describe application-owned multi-run composition as a built-in feature.
