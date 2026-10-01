# Feature Proposal: 2.0-tool-engine

## Metadata
- Feature slug: `2.0-tool-engine`
- Profile: `Moderate`
- Date / owner: 2026-10-01 / Core Runtime Team
- PRD Reference: Subsystem 3 (`tools/`)
- Implementation Plan Reference: Section 3 (`FEAT-06`, `FEAT-07`, `FEAT-11`)

## Problem & Outcome
- **Problem statement**:
  Autonomous LLM agents require reliable, type-safe mechanisms to declare and execute tools. Current approaches in bloated frameworks (LangChain/AutoGen) suffer from brittle schema generation, unhandled JSON parsing failures from malformed model outputs (leading to catastrophic loop crashes), and lack of concurrency barriers between safe read-only tools and mutating operations.
- **Desired observable outcome**:
  A zero-bloat, high-performance tool engine providing:
  1. `BaseTool` abstract contract with automatic Pydantic v2 JSON Schema extraction.
  2. `@tool` ergonomic decorator converting standard Python functions into compliant `BaseTool` instances.
  3. `JSONRepairEngine` that heals malformed LLM JSON strings (markdown fences, trailing commas, unquoted keys, truncated unclosed brackets) before validation.
  4. `ToolRegistry` executing non-mutating tools concurrently (`asyncio.gather`) and mutating tools serially behind an execution barrier.
  5. Strict SOLID single-class-per-file modular architecture under `src/agent_harness/tools/`.
- **Non-goals**:
  - Concrete OS filesystem tools (`read`, `write`, `edit`) and POSIX sandboxing (`bash`), which belong to Milestone v0.2.0 (Feature Groups 3 & 4).
  - External MCP (Model Context Protocol) server connection transports (Milestone v0.3.0).

## Proposed Approach
- **High-level architecture / public seams**:
  - `src/agent_harness/tools/base.py`: Abstract `BaseTool(ABC)` class defining `name`, `description`, `is_mutating`, `parameters_schema`, `get_schema()`, and `execute(**kwargs)`.
  - `src/agent_harness/tools/decorator.py`: `@tool` decorator inspecting function signatures, type annotations, and docstrings to generate `parameters_schema` and instantiate `FunctionTool`.
  - `src/agent_harness/tools/function_tool.py`: Concrete `BaseTool` adapter wrapping decorated callables.
  - `src/agent_harness/tools/result.py`: Typed `ToolResult` model (`tool_call_id`, `name`, `result`, `is_error`, `duration_ms`, `is_mutating`, `terminate`).
  - `src/agent_harness/tools/repair.py`: `JSONRepairEngine` multi-strategy healing pipeline.
  - `src/agent_harness/tools/registry.py`: `ToolRegistry` managing active tools, dispatching calls, and enforcing concurrency barriers.
- **Alternatives rejected and why (Design-it-Twice comparison)**:
  - *Option A: Generic dictionary tool definitions*. Rejected: Loses compile-time type safety, requires manual JSON Schema maintenance, and permits runtime type mismatches.
  - *Option B: Pydantic v2 BaseTool + @tool decorator*. Kept: Standardizes parameter extraction, leverages native Pydantic schema exports, and offers clean pythonic ergonomics.
- **Preserved behavior**:
  - Builds on the established event stream (`tool_preflight`, `tool_start`, `tool_update`, `tool_end`) and `Agent` coroutine while-loop from `1.0-engine-core`.

## Risks & Dependencies
- **Component dependencies**:
  - Standard library `asyncio`, `inspect`, `re`, `json`, `time`.
  - `pydantic>=2.0.0` for schema generation and validation.
- **Security or migration risks**:
  - Malformed JSON repair must not execute code (no `eval()` / `exec()`); it must operate strictly via safe regex and deterministic string transformations.
- **Open questions**:
  - None. Requirements and interfaces are explicitly defined in PRD Section 3.3 and Implementation Plan Section 3.

## Disposition
- Approval decision: `Approved`
- Next skill/action: `/spec-requirements` (finalize `spec.md`)
