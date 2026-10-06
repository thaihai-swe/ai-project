# Feature Specification: 2.0-tool-engine-slice2

## Metadata
- Feature: `2.0-tool-engine-slice2`
- Profile: `Complex`
- Status: `Approved`
- Target Release: `v0.1.0` (Milestone 1)
- Owner: Core Runtime Team
- PRD Reference: Subsystem 3 (`tools/`)
- Implementation Plan Reference: Section 3 (`FEAT-08`, `FEAT-09`, `FEAT-10`)

## Problem Statement
Autonomous agents load all available tools statically in conventional architectures. Loading dozens of tools wastes input tokens on each conversational turn. Large tool sets increase time-to-first-token latency and cause tool selection confusion. The agent harness requires progressive tool disclosure. The harness must expose a minimal baseline of Tier-1 tools. It must mount specialized Tier-2 tools only when needed. It must evict temporary tools after specialized tasks finish.

## Outcome
A progressive tool disclosure and dynamic discovery subsystem:
1. `ToolCatalog` stores deferred tools outside the active conversational schema.
2. `tool_search` meta-tool discovers relevant tools and mounts them into the active registry.
3. Turn-level schema diffing detects additions and removals across consecutive turns.
4. Tool eviction resets the active registry to the baseline Tier-1 tools.
5. Zero third-party framework wrappers with strict single-class-per-file modularity.

## Scope
- **In scope**:
  - **FEAT-08**: Two-tier progressive disclosure separating baseline Tier-1 tools from deferred Tier-2 tools.
  - **FEAT-09**: Dynamic tool discovery meta-tool (`tool_search`) with text search and automatic mounting.
  - **FEAT-10**: Turn-level schema diffing and tool eviction returning active loadouts to Tier-1 baseline.
  - Architectural compliance: `LH-003` single-class-per-file structure in `src/agent_harness/tools/`.
- **Out of scope / non-goals**:
  - Concrete POSIX and filesystem tools (`read`, `write`, `edit`, `glob`, `grep`, `bash`) (Feature Groups 3 & 4 in v0.2.0).
  - External Model Context Protocol (MCP) clients and servers (Feature Group 9 in v0.3.0).
  - Markdown skill parser and frontmatter tool loading (`skill` meta-tool in Feature Group 9).

## Traceability Matrix

| Feature ID | Feature Name | Implementation Plan Interface / Requirement | Spec Acceptance Criteria | Status |
| :--- | :--- | :--- | :--- | :--- |
| **FEAT-08** | Two-Tier Progressive Tool Disclosure | Core Tier 1 upfront; Tier 2 deferred in catalog; 0 tokens until mounted | `AC-001`, `AC-002` | Covered |
| **FEAT-09** | Dynamic Tool Discovery Meta-Tool | `tool_search(query: str, limit: int = 5) -> str`; searches catalog and mounts matching tools | `AC-003`, `AC-004`, `AC-005` | Covered |
| **FEAT-10** | Turn-Level Schema Diffing & Tool Eviction | Compares Turn $N$ and Turn $N-1$ schemas; resets active registry to Tier 1 | `AC-006`, `AC-007`, `AC-008` | Covered |
| **LH-003** | SOLID Modularity | At most one class per source file; clean package re-exports | `AC-009` | Covered |
| **NFR-PERF**| Overhead SLA | Discovery and diffing latency overhead $< 5.0\text{ ms}$ | `AC-010` | Covered |

## User Stories & Journeys (Complex)

### User Story 1 - Two-Tier Progressive Tool Disclosure (Priority: P1) MVP
- **Description**: An agent starts with a minimal Tier-1 tool set. The harness stores specialized tools in `ToolCatalog`. The LLM sees only Tier-1 tools in the initial turn. When authorized or requested, the harness mounts Tier-2 tools into the active registry.
- **Why this priority**: Core progressive disclosure boundary. It eliminates unnecessary prompt tokens.
- **Independent Test**: `pytest tests/test_tools/test_catalog.py -k test_progressive_disclosure`
- **Linked ACs**: `AC-001`, `AC-002`

### User Story 2 - Dynamic Tool Discovery Meta-Tool (Priority: P1) MVP
- **Description**: An LLM agent invokes `tool_search(query="...", limit=5)` to locate specialized tools. The tool queries `ToolCatalog`, mounts matching tools into the active registry, and returns a formatted summary.
- **Why this priority**: Required for autonomous on-demand tool discovery by the LLM.
- **Independent Test**: `pytest tests/test_tools/test_search.py -k test_tool_search_execution`
- **Linked ACs**: `AC-003`, `AC-004`, `AC-005`

### User Story 3 - Turn-Level Schema Diffing & Tool Eviction (Priority: P2)
- **Description**: The harness tracks active tool schemas across turns. It detects when tools are added or removed. When a specialized subtask concludes, the harness evicts Tier-2 tools to restore the Tier-1 baseline.
- **Why this priority**: Prevents tool accumulation and context bloat across long-running sessions.
- **Independent Test**: `pytest tests/test_tools/test_diffing.py -k test_turn_diffing_and_eviction`
- **Linked ACs**: `AC-006`, `AC-007`, `AC-008`

### User Story 4 - Architectural Quality & Performance Budgets (Priority: P2)
- **Description**: All new components adhere to strict SOLID architecture standards and complete within deterministic latency budgets.
- **Why this priority**: Prevents code decay and guarantees sub-millisecond execution overhead.
- **Independent Test**: `pytest tests/test_tools/test_architecture_slice2.py`
- **Linked ACs**: `AC-009`, `AC-010`

## Acceptance Criteria

- `AC-001`: **ToolCatalog Registration and Tool Isolation (FEAT-08)**
  - **Given** tools registered into a `ToolCatalog`,
  - **When** an active `ToolRegistry` exports its schema list via `list_schemas()`,
  - **Then** deferred tools in `ToolCatalog` are completely excluded from the exported schema list.
  - **Verification**: `pytest tests/test_tools/test_catalog.py -k test_deferred_tools_isolation`

- `AC-002`: **Dynamic Tool Mounting from Catalog (FEAT-08)**
  - **Given** a `ToolCatalog` holding deferred tools and an active `ToolRegistry`,
  - **When** a deferred tool is mounted into `ToolRegistry` by name,
  - **Then** the tool becomes accessible in `registry.get(name)` and its schema appears in `registry.list_schemas()`.
  - **Verification**: `pytest tests/test_tools/test_catalog.py -k test_mount_deferred_tool`

- `AC-003`: **Deterministic Text Search Scoring (FEAT-09)**
  - **Given** a `ToolCatalog` containing multiple tools with different descriptions and names,
  - **When** `catalog.search(query, limit)` is called,
  - **Then** tools matching terms in name, description, or parameter fields return in descending relevance order up to `limit`.
  - **Verification**: `pytest tests/test_tools/test_search.py -k test_catalog_search_relevance`

- `AC-004`: **tool_search Meta-Tool Automatic Mounting (FEAT-09)**
  - **Given** an instance of `ToolSearchTool` bound to a `ToolCatalog` and a `ToolRegistry`,
  - **When** `tool_search.execute(query="git", limit=3)` executes,
  - **Then** all matching tools are automatically mounted into `ToolRegistry`, and the execution returns a string listing the mounted tool names and descriptions.
  - **Verification**: `pytest tests/test_tools/test_search.py -k test_tool_search_auto_mount`

- `AC-005`: **tool_search Zero-Match Handling (FEAT-09)**
  - **Given** `tool_search` executed with a query matching no tools in `ToolCatalog`,
  - **When** execution completes,
  - **Then** `is_error` is `False`, the active registry remains unmodified, and the result string reports that no matching tools were found.
  - **Verification**: `pytest tests/test_tools/test_search.py -k test_tool_search_zero_match`

- `AC-006`: **Turn-Level Schema Diff Detection (FEAT-10)**
  - **Given** an active tool registry at Turn $N-1$ and Turn $N$,
  - **When** the harness compares tool loadouts between turns,
  - **Then** the diff correctly identifies `added_tools`, `removed_tools`, and a boolean `has_changed` flag.
  - **Verification**: `pytest tests/test_tools/test_diffing.py -k test_schema_diff_detection`

- `AC-007`: **Tier-2 Tool Eviction and Baseline Reset (FEAT-10)**
  - **Given** a `ToolRegistry` containing baseline Tier-1 tools and dynamically mounted Tier-2 tools,
  - **When** `evict_tier2()` or reset to baseline is invoked,
  - **Then** all Tier-2 tools are removed and all baseline Tier-1 tools remain registered.
  - **Verification**: `pytest tests/test_tools/test_diffing.py -k test_evict_tier2`

- `AC-008`: **Idempotent Eviction (FEAT-10)**
  - **Given** a `ToolRegistry` currently at baseline Tier 1,
  - **When** eviction is invoked multiple consecutive times,
  - **Then** the operation completes without error and the baseline tools remain unchanged.
  - **Verification**: `pytest tests/test_tools/test_diffing.py -k test_idempotent_eviction`

- `AC-009`: **Single-Class-Per-File Modularity (NFR / LH-003)**
  - **Given** all source files under `src/agent_harness/tools/`,
  - **When** inspected for class declarations,
  - **Then** each Python source file contains at most one class definition, and `src/agent_harness/tools/__init__.py` cleanly exports public interfaces.
  - **Verification**: `pytest tests/test_tools/test_architecture_slice2.py -k test_single_class_per_file`

- `AC-010`: **Discovery and Diffing Performance Budget (NFR-PERF)**
  - **Given** a `ToolCatalog` with 100 registered tools,
  - **When** running catalog search and turn schema diffing,
  - **Then** search latency and diff calculation each complete in $< 5.0\text{ ms}$.
  - **Verification**: `pytest tests/test_tools/test_search.py -k test_search_performance`

## Constraints and Risk
- **Constraints**:
  - Pure Python 3.11+ standard library and Pydantic v2 only. No third-party search libraries.
  - Strict compliance with `LH-003` single-class-per-file modular architecture.
- **Dependencies / touchpoints**:
  - `src/agent_harness/tools/base.py` (`BaseTool`)
  - `src/agent_harness/tools/registry.py` (`ToolRegistry`)
  - `src/agent_harness/tools/result.py` (`ToolResult`)
- **Risks and mitigations**:
  - *Risk*: Duplicate tool names between Tier-1 baseline and Tier-2 catalog.
  - *Mitigation*: Reject or handle duplicate registration with explicit validation errors.
  - *Risk*: Evicting tools that are currently executing.
  - *Mitigation*: Eviction occurs at turn boundaries or explicit lifecycle hook points (`finish_turn`), never during active tool execution.
- **Open questions**:
  - None.

## Decisions
- **Locked decisions**:
  - Pure Python standard library implementation for catalog search (token / keyword matching) to avoid external framework bloat.
  - Maintain backward compatibility with existing `ToolRegistry` API while adding progressive disclosure methods.
  - Single-class-per-file modular layout under `src/agent_harness/tools/`.
- **Related `ADR-*`**:
  - `ADR-0010`: Dynamic and Lazy Loading for Tools and Skills
  - `ADR-0011`: Prompt-Cache Alignment Architecture (Static-Head / Dynamic-Tail)
  - `ADR-0002`: Pydantic v2 and JSON Schema for Tool Contracts
