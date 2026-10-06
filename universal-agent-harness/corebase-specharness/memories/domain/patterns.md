# Example Domain — Patterns

> Ownership: Collaborative — skill-updated + user-maintained.
> Updated by: `/context-memory` post-ship sync when a new reusable pattern is confirmed by a completed feature.
> Read by: `/spec-plan`, `/spec-implement` to reuse proven approaches and avoid reinvention.

Proven implementation patterns for this domain. Replace with your domain's actual patterns.

## Repository Pattern

When to use: Whenever domain objects need to be persisted or retrieved.

Key implementation notes:
- The repository interface is defined in the domain layer.
- Concrete implementations live in the infrastructure layer.
- The domain layer never imports from infrastructure.

Citation: Established in initial architecture design.

---

## Two-Tier Progressive Tool Disclosure & Auto-Mounting

When to use: When an agent has access to dozens or hundreds of specialized tools, but presenting all schemas upfront would exceed prompt context budgets or degrade LLM reasoning.

Key implementation notes:
- Maintain passive, unmounted tool definitions in a deferred `ToolCatalog`.
- Only mount core baseline tools (Tier 1) into the active `ToolRegistry`.
- Expose a `tool_search` meta-tool backed by weighted token matching (`3.0` name, `2.0` description, `1.0` parameters) to discover and auto-mount specialized tools on demand.
- Avoid third-party search engines or vector databases for catalog sizes under 500 tools; pure standard library token matching achieves sub-0.1ms retrieval latency.

Citation: Established in `2.0-tool-engine-slice2` (FEAT-08, FEAT-09).

---

## Deterministic Turn-Level Schema Diffing & Eviction

When to use: In multi-turn agent loops where dynamic tool mounting or unmounting can invalidate LLM provider prompt caches or cause context leakage across task boundaries.

Key implementation notes:
- Compare previous turn schemas against current turn schemas using canonical JSON key serialization (`ToolDiffer`).
- Categorize deltas into added, removed, modified, and unchanged tools within $<0.1\text{ ms}$.
- Provide idempotent Tier-2 eviction (`evict_tier2`) at turn boundaries or session resets to drop dynamically mounted tools while preserving baseline Tier-1 tools.

Citation: Established in `2.0-tool-engine-slice2` (FEAT-10, ADR-0010, ADR-0011).

