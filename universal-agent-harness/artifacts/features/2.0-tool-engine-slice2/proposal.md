# Feature Proposal: 2.0-tool-engine-slice2

## Metadata
- Feature slug: `2.0-tool-engine-slice2`
- Profile: `Complex`
- Date / owner: 2026-10-06 / Core Runtime Team

## Problem & Outcome
- **Problem statement:** Statically injecting dozens of tool schemas into the LLM context on every turn incurs a heavy token tax (~10,000 tokens per turn), increases time-to-first-token latency, and causes tool selection confusion. An autonomous agent needs progressive tool disclosure: starting with a minimal Tier-1 core baseline, lazily mounting Tier-2 specialized tools on demand via meta-tools, and evicting temporary tools when specialized tasks complete.
- **Desired observable outcome:**
  1. `ToolCatalog` stores deferred tools with deterministic text search capabilities.
  2. `tool_search(query, limit)` meta-tool searches the catalog, automatically mounts matched tools into the active registry, and reports mounted tools.
  3. Turn-level schema diffing detects additions and removals in active tool definitions across turns.
  4. Tool eviction resets the active registry back to the baseline Tier-1 footprint.
- **Non-goals:** Concrete POSIX/filesystem/MCP tool implementations (scheduled in Feature Groups 3, 4, and 9); dynamic `SKILL.md` parser and frontmatter tool bundling (Subsystem 11).

## Proposed Approach
- **High-level architecture / public seams:**
  - `ToolCatalog`: Manages deferred tools and provides deterministic relevance scoring (term frequency / keyword matching across names, descriptions, and parameter schemas).
  - Progressive disclosure extensions on `ToolRegistry`: Tier-1 baseline demarcation, dynamic mounting of tools, manual and turn-scoped eviction, and active schema diffing between consecutive turns.
  - `ToolSearchTool`: Standard `BaseTool` implementation exposing `tool_search(query: str, limit: int = 5) -> str` that links `ToolCatalog` to `ToolRegistry`.
  - Architecture standards: Strictly adheres to `LH-003` single-class-per-file modularity and pure Python 3.11+ stdlib / Pydantic v2.
- **Alternatives rejected and why (Design-it-Twice comparison):**
  - *Alternative 1 (Static upfront registration with prompt instructions):* Injects all tool schemas and instructs the LLM when to use them. Rejected because it wastes thousands of tokens per turn and causes parameter hallucinations.
  - *Alternative 2 (Heavy external search library like ChromaDB/Whoosh/scikit-learn):* Adds heavy dependencies. Rejected because pure Python tokenization and frequency scoring handles tool catalogs ($< 1,000$ tools) deterministically in $< 1\text{ms}$ with zero external dependencies.
- **Preserved behavior:**
  - Preserves 100% backward compatibility with `BaseTool`, `@tool`, `FunctionTool`, `JSONRepairEngine`, and the parallel/sequential execution barrier in `ToolRegistry`.

## Risks & Dependencies
- **Component dependencies:** Depends on `src/agent_harness/tools/base.py`, `registry.py`, `result.py`.
- **Security or migration risks:** None; all tool discovery and mounting runs in-memory within the local agent runtime process.
- **Open questions (blocking only):** None.

## Disposition
- **Approval decision:** Approved
- **Next skill/action:** `/spec-plan`
