# Session Extracts: 2.0-tool-engine-slice2

<!-- triaged: true, date: 2026-10-06 -->

## Candidates

None pending.

## Triaged Candidates

- [PROMOTED] Inverted-index weighted token relevance search (`3.0` name, `2.0` description, `1.0` parameters) over catalog tools achieves sub-0.1ms deterministic retrieval (0.08ms measured) using standard library primitives without third-party vector/search engines.
  - Triage notes: Promoted to `corebase-specharness/memories/domain/patterns.md` under "Two-Tier Progressive Tool Disclosure & Auto-Mounting".
- [PROMOTED] Two-tier progressive disclosure via decoupled `ToolCatalog` (dormant/deferred) and `ToolRegistry` (active/barrier-managed) limits active schema payload size, with auto-mounting performed by a native `tool_search` meta-tool.
  - Triage notes: Promoted to `corebase-specharness/memories/domain/patterns.md` under "Two-Tier Progressive Tool Disclosure & Auto-Mounting".
- [PROMOTED] Deterministic turn-level schema diffing (`ToolDiffer`) with canonical JSON representation detects additions, removals, and modifications in 0.04ms for 100 tools, enabling fine-grained prompt-cache invalidation decisions.
  - Triage notes: Promoted to `corebase-specharness/memories/domain/patterns.md` under "Deterministic Turn-Level Schema Diffing & Eviction".
- [PROMOTED] Idempotent Tier-2 eviction (`evict_tier2`) isolates specialized dynamic tool lifetime to a single turn or task while protecting baseline Tier-1 tools from inadvertent unmounting.
  - Triage notes: Promoted to `corebase-specharness/memories/domain/patterns.md` under "Deterministic Turn-Level Schema Diffing & Eviction".

## Post-Ship Sync

- **Status**: Completed
- **Date**: 2026-10-06
- **Summary**:
  - Promoted two-tier progressive tool disclosure, dynamic `tool_search` meta-tool mounting, and sub-millisecond turn schema diffing patterns into `corebase-specharness/memories/domain/patterns.md`.
