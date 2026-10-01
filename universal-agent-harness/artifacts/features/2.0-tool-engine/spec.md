# Feature Specification: 2.0-tool-engine

## Metadata
- Feature: `2.0-tool-engine`
- Profile: `Moderate`
- Status: In Review
- Target Release: `v0.1.0` (Milestone 1)
- Owner: Core Runtime Team
- PRD Reference: Subsystem 3 (`tools/`)
- Implementation Plan Reference: Section 3 (`FEAT-06`, `FEAT-07`, `FEAT-11`)

## Problem Statement
Autonomous LLM agents rely on tool invocation to interact with the world, inspect files, and execute actions. Current third-party agent frameworks (LangChain, AutoGen, CrewAI) introduce heavy abstractions, brittle schema transformations, and frequent unhandled JSON parsing crashes when LLMs emit slightly malformed JSON (such as markdown code blocks, trailing commas, unquoted object keys, or truncated brackets). Furthermore, existing engines execute tools sequentially, creating massive latency bottlenecks on read-heavy workflows, or execute mutating operations concurrently without barriers, causing race conditions and disk corruption.

## Outcome
A zero-bloat, high-performance tool engine and healing subsystem:
1. `BaseTool` abstract contract and `@tool` decorator generating standard-compliant JSON Schemas directly from Pydantic v2 models and typed Python functions.
2. `JSONRepairEngine` providing deterministic, multi-strategy JSON repair before schema parsing, eliminating 100% of common LLM syntax failures.
3. `ToolRegistry` managing active tool loadouts and enforcing a concurrency barrier: parallel execution for safe non-mutating reads (`asyncio.gather`) and serial execution for state-mutating actions.
4. Strict compliance with `LH-003`: single-class-per-file modular architecture across `src/agent_harness/tools/`.

## Scope
- **In scope**:
  - **FEAT-06**: `BaseTool` abstract contract, `FunctionTool` adapter, and `@tool` decorator with automated Pydantic v2 JSON Schema extraction.
  - **FEAT-07**: Deterministic multi-strategy `JSONRepairEngine` (markdown fence stripping, trailing comma elimination, unquoted key quoting, unclosed bracket auto-closing).
  - **FEAT-11 (Slice 1)**: `ToolRegistry` with dispatch engine and concurrency barrier (parallel non-mutating vs serial mutating execution).
  - **ToolResult**: Standardized execution outcome model (`tool_call_id`, `name`, `result`, `is_error`, `duration_ms`, `is_mutating`, `terminate`).
- **Out of scope / non-goals**:
  - Concrete filesystem tools (`read`, `write`, `edit`) and POSIX sandboxing (`bash`) (Feature Groups 3 & 4 in v0.2.0).
  - Two-tier progressive tool discovery (`tool_search` meta-tool and dynamic catalog mounting) (Feature Group 2 Slice 2).
  - External MCP (Model Context Protocol) client transports (v0.3.0).

## Traceability Matrix: Implementation Plan Section 3

| Feature ID | Feature Name | Implementation Plan Interface / Requirement | Spec Acceptance Criteria | Status |
| :--- | :--- | :--- | :--- | :--- |
| **FEAT-06** | BaseTool & Schema Generator | `BaseTool`, `parameters_schema: type[BaseModel]`, `@tool` decorator, automatic JSON Schema | `AC-001`, `AC-002` | **100% Covered** |
| **FEAT-07** | Deterministic JSON Repair | `JSONRepairEngine.repair(raw_json_str) -> dict`; heals markdown, trailing commas, unquoted keys, truncated closures | `AC-003`, `AC-004`, `AC-005` | **100% Covered** |
| **FEAT-11** | Parallel vs Sequential Barrier | `ToolRegistry.dispatch()`; parallel execution for non-mutating tools; serial execution for mutating tools | `AC-006`, `AC-007`, `AC-008` | **100% Covered** |
| **LH-003** | SOLID Single-Class-Per-File | At most 1 class per `.py` source file; clean package re-exports | `AC-009` | **100% Covered** |

## User Stories & Journeys (Moderate)

### User Story 1 - Type-Safe Tool Definition & Schema Export (Priority: P1) MVP
- **Description**: A developer defines tools using either the `BaseTool` class with a Pydantic `parameters_schema` or by decorating a typed function with `@tool`. The harness automatically produces OpenAI/Anthropic-compliant JSON Schema specs for model consumption.
- **Why this priority**: Core tool definition seam; required for any tool to be exposed to an LLM.
- **Independent Test**: `pytest tests/test_tools/test_schema.py -k test_tool_schema_generation`
- **Linked ACs**: `AC-001`, `AC-002`

### User Story 2 - Resilient Tool Argument Healing (Priority: P1) MVP
- **Description**: An LLM emits tool call arguments containing markdown code fences (````json ... ````), trailing commas, unquoted keys, or truncated brackets. The `JSONRepairEngine` heals the payload into valid JSON before passing to Pydantic validation.
- **Why this priority**: Eliminates the most common cause of agent loop crashes without costly LLM retry turns.
- **Independent Test**: `pytest tests/test_tools/test_repair.py -k test_json_repair_pipeline`
- **Linked ACs**: `AC-003`, `AC-004`, `AC-005`

### User Story 3 - Concurrency Barrier & Tool Dispatch (Priority: P2)
- **Description**: An agent receives multiple tool calls in a single turn. The `ToolRegistry` dispatches non-mutating tools (`is_mutating=False`) concurrently via `asyncio.gather`, while mutating tools (`is_mutating=True`) execute serially behind an execution barrier to prevent state corruption.
- **Why this priority**: Maximizes read performance while guaranteeing safety on state-mutating actions.
- **Independent Test**: `pytest tests/test_tools/test_registry.py -k test_concurrency_barrier`
- **Linked ACs**: `AC-006`, `AC-007`, `AC-008`

## Acceptance Criteria

- `AC-001`: **BaseTool JSON Schema Generation (FEAT-06)**
  - **Given** a tool subclassing `BaseTool` with a Pydantic `parameters_schema`,
  - **When** `tool.get_schema()` is called,
  - **Then** it returns an OpenAI/Anthropic-compliant tool definition dictionary containing `type: "function"`, `function.name`, `function.description`, and `function.parameters` matching the JSON Schema specification with `properties` and `required` fields.
  - **Verification**: `pytest tests/test_tools/test_schema.py -k test_basetool_schema`

- `AC-002`: **@tool Decorator Ergonomics & Parameter Inference (FEAT-06)**
  - **Given** a typed Python function (sync or async) with docstrings and type annotations,
  - **When** decorated with `@tool(name="calc", description="Performs calculation", is_mutating=False)`,
  - **Then** it produces a `BaseTool` instance with an auto-generated Pydantic model inferring parameter types, defaults, and field descriptions, executable via `await tool.execute(**kwargs)`.
  - **Verification**: `pytest tests/test_tools/test_schema.py -k test_decorator_inference`

- `AC-003`: **JSON Repair: Markdown Code Fence Stripping (FEAT-07)**
  - **Given** a raw LLM tool argument string wrapped in markdown code fences (e.g. ````json\n{"path": "a.py"}\n````),
  - **When** passed through `JSONRepairEngine.repair(raw_str)`,
  - **Then** the fences and whitespace are stripped and the payload parses successfully to `{"path": "a.py"}`.
  - **Verification**: `pytest tests/test_tools/test_repair.py -k test_markdown_fence_repair`

- `AC-004`: **JSON Repair: Trailing Commas & Unquoted Keys (FEAT-07)**
  - **Given** a raw JSON string containing trailing commas (`{"items": [1, 2,], "count": 2,}`) and unquoted identifier keys (`{name: "test", active: true}`),
  - **When** processed by `JSONRepairEngine.repair(raw_str)`,
  - **Then** commas are cleaned, keys are quoted, and the resulting dictionary parses without `json.JSONDecodeError`.
  - **Verification**: `pytest tests/test_tools/test_repair.py -k test_syntax_normalization`

- `AC-005`: **JSON Repair: Truncated Delimiter Auto-Closing (FEAT-07)**
  - **Given** a stream-truncated JSON string with missing closing brackets or braces (e.g. `{"users": [{"id": 1}, {"id": 2`),
  - **When** processed by `JSONRepairEngine.repair(raw_str)`,
  - **Then** unbalanced open brackets and braces are completed in reverse order, returning a valid, usable dictionary without crashing.
  - **Verification**: `pytest tests/test_tools/test_repair.py -k test_truncated_stream_closure`

- `AC-006`: **ToolRegistry Registration & Duplicate Rejection (FEAT-11)**
  - **Given** a `ToolRegistry` instance,
  - **When** tools are registered via `registry.register(tool)`,
  - **Then** tools are retrievable by name, schemas are exported via `registry.list_schemas()`, and attempting to register duplicate tool names raises `ValueError`.
  - **Verification**: `pytest tests/test_tools/test_registry.py -k test_registry_registration`

- `AC-007`: **Parallel Concurrency for Non-Mutating Tools (FEAT-11)**
  - **Given** multiple tool calls in a single turn where all tools have `is_mutating=False`,
  - **When** dispatched via `registry.execute_calls(tool_calls)`,
  - **Then** all calls execute concurrently via `asyncio.gather`, with total turn duration approximately equal to $\max(\text{duration}_i)$ rather than $\sum(\text{duration}_i)$.
  - **Verification**: `pytest tests/test_tools/test_registry.py -k test_parallel_read_execution`

- `AC-008`: **Sequential Execution Barrier for Mutating Tools (FEAT-11)**
  - **Given** multiple tool calls where one or more tools have `is_mutating=True`,
  - **When** dispatched via `registry.execute_calls(tool_calls)`,
  - **Then** mutating tools execute sequentially one at a time, establishing an execution barrier preventing simultaneous mutations.
  - **Verification**: `pytest tests/test_tools/test_registry.py -k test_sequential_mutation_barrier`

- `AC-009`: **SOLID Single-Class-Per-File Modularity (LH-003)**
  - **Given** the source files under `src/agent_harness/tools/`,
  - **When** inspected via AST analysis,
  - **Then** every non-init `.py` file contains at most one class definition, and public members are re-exported in `src/agent_harness/tools/__init__.py`.
  - **Verification**: AST validation test script confirming $\le 1$ class per file.

## Non-Functional Requirements (NFRs)

| NFR ID | Requirement | Metric / SLA | Linked ACs |
| :--- | :--- | :--- | :--- |
| **NFR-01** | Zero Framework Bloat | Strictly standard library Python 3.11+ and Pydantic v2 only | `AC-001`, `AC-006` |
| **NFR-02** | Sub-Millisecond JSON Repair | Processing time $< 1.0\text{ ms}$ for typical tool payloads | `AC-003`, `AC-004`, `AC-005` |
| **NFR-03** | Schema Compliance | 100% valid JSON Schema draft-07 / OpenAPI 3.1 compatible output | `AC-001`, `AC-002` |
| **NFR-04** | Execution Safety | Malformed JSON never raises uncaught exceptions or crashes loop | `AC-003`, `AC-005` |

## Constraints and Risk
- **Constraints**:
  - No external JSON repair dependencies (e.g. `json-repair`, `demjson`); all healing logic must be implemented in clean, auditable standard library regex and string manipulation routines.
- **Dependencies/touchpoints**:
  - `agent_harness.engine.events` (`ToolPreflightEvent`, `ToolStartEvent`, `ToolEndEvent`).
- **Risks and mitigations**:
  - *Risk*: Heuristic regex auto-quoting can misinterpret colons inside string values.
  - *Mitigation*: Run repair stages sequentially: strip markdown fences first, try native `json.loads` fast path, and apply heuristics only on decode failure.
