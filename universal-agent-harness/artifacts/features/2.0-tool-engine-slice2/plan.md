# Implementation Plan: 2.0-tool-engine-slice2

## Metadata
- Feature/profile: `2.0-tool-engine-slice2` / `Complex`
- Spec approved date: 2026-10-06
- Status: Ready
- Target Release: `v0.1.0` (Milestone 1)
- PRD Reference: Subsystem 3 (`tools/`)
- Implementation Plan Reference: Section 3 (`FEAT-08`, `FEAT-09`, `FEAT-10`)

## Technical Context
- **Language/Version**: Python 3.11+ (Targeted on Python 3.14 runtime)
- **Primary Dependencies**: `pydantic>=2.0.0`, standard library `asyncio`, `re`, `json`, `time`, `typing`
- **Storage/Data**: In-memory deferred tool inventory (`ToolCatalog`), active execution registry (`ToolRegistry`), diff carrier (`ToolDiffResult`)
- **Target Platform**: POSIX platforms (Linux x86_64/aarch64, macOS Darwin)
- **Performance Goals**:
  - Catalog search latency $< 5.0\text{ ms}$ for catalogs up to 100 tools (`AC-010`, `NFR-PERF`)
  - Turn-level schema diff calculation latency $< 1.0\text{ ms}$ (`AC-010`, `NFR-PERF`)
  - Tool mounting and eviction execution overhead $< 0.1\text{ ms}$
- **Key Constraints**:
  - **Strictly Zero High-Level Frameworks**: No LangChain, AutoGen, CrewAI, Chroma, or scikit-learn dependencies.
  - **Pure Python Standard Library**: Tokenization, frequency ranking, and set diffing implemented using Python standard library primitives.
  - **SOLID Single-Class-Per-File**: Every `.py` module in `src/agent_harness/tools/` must contain at most one class definition (`LH-003`).
  - **Backward Compatibility**: Full backward compatibility with Slice 1 `BaseTool`, `@tool`, and `ToolRegistry` execution barrier mechanics.

## Constraints
- **Non-goals**:
  - Concrete POSIX and filesystem tools (`read`, `write`, `edit`, `glob`, `grep`, `bash`), scheduled in Feature Groups 3 and 4 (v0.2.0).
  - External Model Context Protocol (MCP) transports (Feature Group 9 in v0.3.0).
  - Dynamic `SKILL.md` parser and frontmatter tool loading (Feature Group 9 in v0.3.0).
- **Security/trust boundaries**:
  - Tool discovery, mounting, and execution occur strictly in-process within local memory.
  - Dynamic tool argument parsing validated through Pydantic v2 schemas before execution.
  - No `eval()`, `exec()`, or dynamic code execution in tool discovery or search tokenization.
- **Preserved behavior**:
  - Existing `ToolRegistry.register()`, `get()`, `list_tools()`, `list_schemas()`, `execute_call()`, and `execute_calls()` contracts remain unchanged.
  - Parallel non-mutating and sequential mutating execution barrier mechanics remain intact.

## Approach: Technical Design & Architecture

### Deep Module Map & Responsibilities (Single Class Per File)

```
src/agent_harness/tools/
├── __init__.py                 # Re-exports public symbols and contracts
├── base.py                     # Class: BaseTool (Abstract Pydantic v2 tool contract)
├── result.py                   # Class: ToolResult (Standardized execution outcome model)
├── function_tool.py            # Class: FunctionTool (Callable adapter)
├── decorator.py                # Function/Factory: tool (@tool decorator)
├── repair.py                   # Class: JSONRepairEngine (Deterministic syntax healing)
├── registry.py                 # Class: ToolRegistry (Extended for progressive tiers and eviction)
├── catalog.py                  # Class: ToolCatalog (NEW: Deferred tool inventory & text search)
├── search_params.py            # Class: ToolSearchParams (NEW: Pydantic v2 schema for tool_search)
├── search.py                   # Class: ToolSearchTool (NEW: Meta-tool for discovery & auto-mounting)
├── diff_result.py              # Class: ToolDiffResult (NEW: Pydantic model for schema diff outcome)
└── differ.py                   # Class: ToolDiffer (NEW: Turn-level tool loadout diff calculator)
```

### Dependency Direction & Layering

```
  ┌────────────────────────────────────────────────────────┐
  │                 Agent Coroutine Loop                   │
  └─────────────┬────────────────────────────┬─────────────┘
                │                            │
                ▼                            ▼
      ┌──────────────────┐          ┌──────────────────┐
      │   ToolDiffer     │          │  ToolSearchTool  │
      └─────────┬────────┘          └─────────┬────────┘
                │ uses                        │ mounts into
                ▼                             ▼
      ┌──────────────────┐          ┌──────────────────┐
      │  ToolDiffResult  │          │   ToolRegistry   │◄─────────┐
      └──────────────────┘          └─────────┬────────┘          │
                                              │                   │
                                              │ queries & mounts  │
                                              ▼                   │
                                    ┌──────────────────┐          │
                                    │   ToolCatalog    │──────────┘
                                    └─────────┬────────┘
                                              │ holds
                                              ▼
                                    ┌──────────────────┐
                                    │     BaseTool     │
                                    └──────────────────┘
```

### Module Specifications & Public Seams

#### 1. `src/agent_harness/tools/catalog.py` (`ToolCatalog`)
- **Responsibility**: Manages the inventory of deferred Tier-2 tools and performs relevance-ranked text searches.
- **State**:
  - `_tools: dict[str, BaseTool]` mapping tool names to tool instances.
- **Public Seam**:
  ```python
  class ToolCatalog:
      def __init__(self) -> None: ...
      def register(self, tool: BaseTool) -> None: ...
      def get(self, name: str) -> BaseTool: ...
      def has_tool(self, name: str) -> bool: ...
      def list_tools(self) -> list[BaseTool]: ...
      def search(self, query: str, limit: int = 5) -> list[BaseTool]: ...
  ```
- **Deterministic Relevance Ranking Algorithm**:
  - Tokenizes the query into lowercase alphanumeric words.
  - If query is empty or contains no alphanumeric tokens, returns `[]`.
  - For each tool in `_tools`:
    - Name score: token match in tool name multiplied by weight $3.0$.
    - Description score: token overlap in tool description multiplied by weight $2.0$.
    - Schema score: token overlap in parameter schema property names and descriptions multiplied by weight $1.0$.
    - Combined score: sum of name, description, and schema scores.
  - Filters tools with score $> 0$.
  - Sorts candidates descending by score, breaking ties by tool name ascending.
  - Returns top candidates sliced to `limit`.
- **Deletion Test**: Deleting `ToolCatalog` forces deferred storage and search logic into `ToolRegistry` or `Agent`, violating single responsibility and mixing passive storage with active execution.

#### 2. `src/agent_harness/tools/registry.py` (`ToolRegistry` Extensions)
- **Responsibility**: Manages active tool loadouts, progressive disclosure tiers, and dispatch concurrency barriers.
- **State**:
  - `_tools: dict[str, BaseTool]` mapping active tool names to tool instances.
  - `_tier2_names: set[str]` tracking which active tools belong to Tier 2.
- **Public Seam Extensions**:
  ```python
  def register(self, tool: BaseTool, is_tier2: bool = False) -> None: ...
  def mount(self, tool: BaseTool) -> None: ...
  def mount_from_catalog(self, catalog: ToolCatalog, name: str) -> BaseTool: ...
  def unmount(self, name: str) -> None: ...
  def evict_tier2(self) -> list[str]: ...
  def list_tier1_tools(self) -> list[BaseTool]: ...
  def list_tier2_tools(self) -> list[BaseTool]: ...
  def is_tier2(self, name: str) -> bool: ...
  ```
- **Invariants**:
  - `register(tool)` defaults to `is_tier2=False` (Tier-1 baseline), guaranteeing complete backward compatibility.
  - `mount(tool)` adds or updates a tool marked as Tier 2.
  - `mount_from_catalog(catalog, name)` fetches the tool from `catalog` and mounts it as Tier 2 into the active registry.
  - `evict_tier2()` removes only tools in `_tier2_names`. All Tier-1 baseline tools remain registered.
  - `evict_tier2()` is idempotent: calling it when `_tier2_names` is empty returns `[]` without error.
  - `list_schemas()` returns schemas for all currently active tools (`list_tools()`).

#### 3. `src/agent_harness/tools/search_params.py` (`ToolSearchParams`)
- **Responsibility**: Pydantic v2 input schema for `tool_search` arguments.
- **Public Seam**:
  ```python
  class ToolSearchParams(BaseModel):
      model_config = ConfigDict(extra="forbid")
      query: str = Field(description="Search keywords to discover relevant tools in the catalog.")
      limit: int = Field(default=5, ge=1, le=20, description="Maximum number of tools to return.")
  ```

#### 4. `src/agent_harness/tools/search.py` (`ToolSearchTool`)
- **Responsibility**: Standard `BaseTool` allowing LLM agents to search the deferred catalog and mount tools on demand.
- **Public Seam**:
  ```python
  class ToolSearchTool(BaseTool):
      name: str = "tool_search"
      description: str = "Search the tool catalog for deferred tools by keyword and mount them into active loadout."
      is_mutating: bool = False
      parameters_schema: type[BaseModel] = ToolSearchParams

      def __init__(self, catalog: ToolCatalog, registry: ToolRegistry) -> None: ...
      async def execute(self, tool_call_id: str = "", query: str = "", limit: int = 5) -> ToolResult: ...
  ```
- **Execution Flow**:
  1. Executes `matches = self._catalog.search(query=query, limit=limit)`.
  2. If `matches` is empty:
     - Returns `ToolResult(tool_call_id=tool_call_id, name="tool_search", result=f"No tools found matching '{query}'.", is_error=False)`.
  3. If `matches` contains tools:
     - Iterates over `matches`, calling `self._registry.mount(tool)` for each match.
     - Formats output string:
       `Mounted {count} tool(s):\n- {name}: {description}\n  Parameters: {param_names}`
     - Returns `ToolResult(tool_call_id=tool_call_id, name="tool_search", result=formatted_output, is_error=False)`.

#### 5. `src/agent_harness/tools/diff_result.py` (`ToolDiffResult`)
- **Responsibility**: Value carrier representing active schema changes between turns.
- **Public Seam**:
  ```python
  class ToolDiffResult(BaseModel):
      model_config = ConfigDict(extra="forbid")
      added_tools: list[str] = Field(default_factory=list)
      removed_tools: list[str] = Field(default_factory=list)
      has_changed: bool = False
  ```

#### 6. `src/agent_harness/tools/differ.py` (`ToolDiffer`)
- **Responsibility**: Calculates additions, removals, and change status between consecutive turn tool sets.
- **Public Seam**:
  ```python
  class ToolDiffer:
      @staticmethod
      def diff(
          previous_tools: list[str] | list[BaseTool],
          current_tools: list[str] | list[BaseTool],
      ) -> ToolDiffResult: ...
  ```
- **Behavior**:
  - Extracts tool name sets from previous and current inputs.
  - Computes `added = sorted(list(current_set - previous_set))`.
  - Computes `removed = sorted(list(previous_set - current_set))`.
  - Sets `has_changed = bool(added or removed)`.
  - Returns `ToolDiffResult`.

### State Machine for Progressive Tool Disclosure

```
       ┌────────────────────────┐
       │   Agent Session Init   │
       └───────────┬────────────┘
                   │ registers Tier-1 baseline
                   ▼
       ┌────────────────────────┐
       │  Baseline State        │◄──────────────────────────┐
       │  (Only Tier-1 Active)  │                           │
       └───────────┬────────────┘                           │
                   │ LLM calls tool_search(query)           │
                   ▼                                        │ evict_tier2()
       ┌────────────────────────┐                           │ (finish_turn hook)
       │  Discovered State      │                           │
       │  (Matches Mounted)     │                           │
       └───────────┬────────────┘                           │
                   │ Turn execution completes               │
                   └────────────────────────────────────────┘
```

## Alternatives Considered (Design-it-Twice Comparison)

| Dimension | Option A (Chosen) | Option B (Rejected) | Evaluation & Trade-off Rationale |
| :--- | :--- | :--- | :--- |
| **Catalog Architecture** | Separate `ToolCatalog` and `ToolRegistry` classes. | Single `ToolRegistry` with hidden visibility flags. | **Option A chosen**: Keeps execution dispatch decoupled from deferred storage and text indexing. Option B violates SRP and risks accidental execution of hidden tools. |
| **Search Mechanism** | Pure Python standard library weighted token frequency scoring. | External vector database (e.g. Chroma, FAISS) or NLP library. | **Option A chosen**: Meets $< 5.0\text{ ms}$ latency budget, introduces 0 dependencies, and executes deterministically across all environments without GPU or C-extension requirements. |
| **Meta-Tool Interface** | Standard `BaseTool` subclass (`ToolSearchTool`) using Pydantic v2. | Custom loop parser intercepting special text syntax. | **Option A chosen**: Leverages native LLM function calling contracts across all model providers. Option B breaks standard tool event streams and vendor compatibility. |
| **Schema Diffing** | Dedicated static calculator `ToolDiffer` returning typed `ToolDiffResult`. | State mutation inside `ToolRegistry.diff()`. | **Option A chosen**: Pure functional calculation without side effects; testable with arbitrary tool lists across turns. |

## Complexity Tracking

| Violation / Shortcut | Why Needed | Simpler Alternative Rejected Because |
| :--- | :--- | :--- |
| Dedicated `ToolSearchParams` file (`search_params.py`) | Adheres strictly to `LH-003` single-class-per-file constraint. | Inlining Pydantic model into `search.py` violates the repository architectural gate in `test_solid_single_class_per_file_in_tools_package`. |
| Dedicated `ToolDiffResult` file (`diff_result.py`) | Adheres strictly to `LH-003` single-class-per-file constraint. | Inlining into `differ.py` violates the repository architectural gate. |
| Two separate registries (`ToolCatalog` vs `ToolRegistry`) | Enforces clear separation between passive deferred storage and active dispatch with concurrency barriers. | Merging into one class creates a bloated multi-responsibility class exceeding 400 lines and mixes search indexing with asyncio barriers. |

## Delivery

### Ordered Roadmap & Milestones
1. **Milestone 1: Deferred Tool Storage & Text Search**
   - Implement `ToolCatalog` with weighted relevance scoring in `src/agent_harness/tools/catalog.py` (`AC-001`, `AC-003`, `AC-010`).
   - Deliver unit test coverage in `tests/test_tools/test_catalog.py` and `tests/test_tools/test_search.py`.
2. **Milestone 2: Progressive Disclosure & Eviction in Registry**
   - Extend `ToolRegistry` in `src/agent_harness/tools/registry.py` with `mount()`, `mount_from_catalog()`, `unmount()`, and `evict_tier2()` (`AC-001`, `AC-002`, `AC-007`, `AC-008`).
   - Deliver unit test coverage in `tests/test_tools/test_diffing.py`.
3. **Milestone 3: Dynamic Discovery Meta-Tool**
   - Implement `ToolSearchParams` in `src/agent_harness/tools/search_params.py`.
   - Implement `ToolSearchTool` in `src/agent_harness/tools/search.py` (`AC-004`, `AC-005`).
   - Deliver unit test coverage in `tests/test_tools/test_search.py`.
4. **Milestone 4: Turn-Level Schema Diffing**
   - Implement `ToolDiffResult` in `src/agent_harness/tools/diff_result.py`.
   - Implement `ToolDiffer` in `src/agent_harness/tools/differ.py` (`AC-006`, `AC-010`).
   - Deliver unit test coverage in `tests/test_tools/test_diffing.py`.
5. **Milestone 5: Architectural Verification & Export Consolidation**
   - Update `src/agent_harness/tools/__init__.py` to re-export public classes.
   - Verify `LH-003` compliance via `tests/test_tools/test_architecture_slice2.py` (`AC-009`).
   - Run end-to-end integration tests verifying zero regressions across all 46 existing tests.

### Failure Modes & Mitigations
- **Failure Mode 1: Duplicate tool name in catalog and registry**
  - *Mitigation*: `ToolCatalog.register()` raises `ValueError` on duplicates; `ToolRegistry.mount()` handles idempotency cleanly.
- **Failure Mode 2: Search query contains special characters or empty string**
  - *Mitigation*: Tokenizer sanitizes non-alphanumeric characters; empty query returns `[]` safely without exception.
- **Failure Mode 3: Evicting tools during active execution**
  - *Mitigation*: Eviction occurs only at turn boundaries or explicit lifecycle hook points (`finish_turn`), never during active tool calls.

### Verification Matrix

| Acceptance Criterion | Verification Command | Expected Outcome |
| :--- | :--- | :--- |
| `AC-001` (Isolation) | `.venv/bin/pytest tests/test_tools/test_catalog.py -k test_deferred_tools_isolation` | Deferred tools excluded from `list_schemas()` |
| `AC-002` (Mounting) | `.venv/bin/pytest tests/test_tools/test_catalog.py -k test_mount_deferred_tool` | Mounted tools appear in `list_schemas()` |
| `AC-003` (Relevance) | `.venv/bin/pytest tests/test_tools/test_search.py -k test_catalog_search_relevance` | Matches ranked by score descending |
| `AC-004` (Auto-mount) | `.venv/bin/pytest tests/test_tools/test_search.py -k test_tool_search_auto_mount` | Discovered tools mounted into registry |
| `AC-005` (Zero-match) | `.venv/bin/pytest tests/test_tools/test_search.py -k test_tool_search_zero_match` | Non-error diagnostic response returned |
| `AC-006` (Diffing) | `.venv/bin/pytest tests/test_tools/test_diffing.py -k test_schema_diff_detection` | Accurately identifies added and removed tools |
| `AC-007` (Eviction) | `.venv/bin/pytest tests/test_tools/test_diffing.py -k test_evict_tier2` | Tier 2 removed; Tier 1 preserved |
| `AC-008` (Idempotency)| `.venv/bin/pytest tests/test_tools/test_diffing.py -k test_idempotent_eviction` | Consecutive evictions succeed cleanly |
| `AC-009` (LH-003) | `.venv/bin/pytest tests/test_tools/test_architecture_slice2.py` | At most one class per source file |
| `AC-010` (SLA Budget) | `.venv/bin/pytest tests/test_tools/test_search.py -k test_search_performance` | Search overhead $< 5.0\text{ ms}$ |
