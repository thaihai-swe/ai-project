# Implementation Plan: 2.0-tool-engine

## Metadata
- Feature/profile: `2.0-tool-engine` / `Moderate`
- Spec approved date: 2026-10-01
- Status: Ready
- Target Release: `v0.1.0` (Milestone 1)
- PRD Reference: Subsystem 3 (`tools/`)
- Implementation Plan Reference: Section 3 (`FEAT-06`, `FEAT-07`, `FEAT-11`)

## Technical Context
- **Language/Version**: Python 3.11+ (Targeted on 3.14 runtime)
- **Primary Dependencies**: `pydantic>=2.0.0`, standard library `asyncio`, `inspect`, `re`, `json`, `time`
- **Storage/Data**: In-memory tool registry; tool executions wrapped in typed `ToolResult` models
- **Target Platform**: POSIX systems (Linux x86_64/aarch64, macOS Darwin)
- **Performance Goals**:
  - JSON Repair latency $< 1.0\text{ ms}$ overhead (`AC-003`, `AC-004`, `AC-005`, `NFR-02`)
  - Concurrency barrier efficiency: parallel non-mutating execution time $\approx \max(\text{duration}_i)$ (`AC-007`)
  - Zero third-party framework overhead (`NFR-01`)
- **Key Constraints**:
  - **Strictly No High-Level Frameworks**: No LangChain, AutoGen, CrewAI tool wrappers.
  - **SOLID Single-Class-Per-File**: Every `.py` module under `src/agent_harness/tools/` encapsulates at most one class.

## Constraints
- **Non-goals**:
  - Concrete filesystem tools (`read`, `write`, `edit`) and POSIX sandboxing (`bash`), which belong to Milestone v0.2.0 (Feature Groups 3 & 4).
  - Two-tier progressive disclosure meta-tools (`tool_search`), deferred to Feature Group 2 Slice 2.
  - External MCP (Model Context Protocol) client connections (Milestone v0.3.0).
- **Security/trust boundaries**:
  - In-process tool dispatch and memory validation.
  - No `eval()` or `exec()` used in JSON repair or argument parsing; strictly standard library string operations and `json.loads`.
- **Preserved behavior**:
  - Reusable by the core `Agent.prompt()` while-loop developed in `1.0-engine-core`.

## Approach: Technical Design & Architecture

### Deep Module Map & Responsibilities (Single Class Per File)

```
src/agent_harness/
├── exceptions/
│   └── tool.py                     # Class: ToolError (Tool execution and lookup failures)
│
└── tools/                          # Dynamic Tool Engine & JSON Healing Subsystem
    ├── __init__.py                 # Re-exports BaseTool, FunctionTool, ToolResult, tool, etc.
    ├── base.py                     # Class: BaseTool (Abstract Pydantic v2 tool contract)
    ├── result.py                   # Class: ToolResult (Standardized execution outcome model)
    ├── function_tool.py            # Class: FunctionTool (Adapter wrapping Python callables)
    ├── decorator.py                # Function/Factory: tool (@tool decorator implementation)
    ├── repair.py                   # Class: JSONRepairEngine (Multi-strategy deterministic healing)
    └── registry.py                 # Class: ToolRegistry (Active catalog & concurrency barrier)
```

### Module Specifications & Seams

#### 1. `src/agent_harness/tools/base.py` (`BaseTool`)
- **Responsibility**: Abstract base class defining the contract for all tools in the harness.
- **Interface**:
  ```python
  class BaseTool(ABC):
      name: str
      description: str
      is_mutating: bool = False
      parameters_schema: type[BaseModel]

      def get_schema(self) -> dict[str, Any]: ...
      @abstractmethod
      async def execute(self, **kwargs: Any) -> ToolResult: ...
  ```
- **Seam**: `get_schema()` produces standard-compliant OpenAI/Anthropic function schemas:
  `{"type": "function", "function": {"name": ..., "description": ..., "parameters": schema_dict}}`.
  Tests verify schemas against JSON Schema draft-07.

#### 2. `src/agent_harness/tools/result.py` (`ToolResult`)
- **Responsibility**: Standardized data carrier capturing tool execution output, latency, and status.
- **Interface**:
  ```python
  class ToolResult(BaseModel):
      model_config = ConfigDict(extra="forbid")

      tool_call_id: str
      name: str
      result: str = ""
      is_error: bool = False
      duration_ms: int = 0
      is_mutating: bool = False
      terminate: bool = False
  ```

#### 3. `src/agent_harness/tools/function_tool.py` (`FunctionTool`)
- **Responsibility**: Concrete `BaseTool` adapter wrapping arbitrary Python functions (sync or async).
- **Interface**:
  - Inspects callable, validates arguments against `parameters_schema`, records execution duration, catches exceptions, and wraps output into `ToolResult`.

#### 4. `src/agent_harness/tools/decorator.py` (`@tool`)
- **Responsibility**: Ergonomic decorator converting typed Python functions into `FunctionTool` instances.
- **Interface**:
  ```python
  def tool(
      name: str | None = None,
      description: str | None = None,
      is_mutating: bool = False,
  ) -> Callable[[Callable[..., Any]], FunctionTool]: ...
  ```
- **Behavior**: Uses `inspect.signature` and `pydantic.create_model` to generate `parameters_schema` automatically from type hints and docstrings.

#### 5. `src/agent_harness/tools/repair.py` (`JSONRepairEngine`)
- **Responsibility**: Multi-strategy deterministic healing of malformed LLM tool arguments before Pydantic validation.
- **Interface**:
  ```python
  class JSONRepairEngine:
      @classmethod
      def repair(cls, raw: str | dict[str, Any]) -> dict[str, Any]: ...
  ```
- **Healing Pipeline**:
  1. *Passthrough*: If input is already a dictionary, return immediately.
  2. *Fast-path*: Try `json.loads(raw.strip())`.
  3. *Fence Stripping*: Remove markdown wrappers (````json\n...\n```` or ````\n...\n````).
  4. *Comma Cleanup*: Remove trailing commas before `}` or `]`.
  5. *Unquoted Key Normalization*: Regex scan for `{identifier: ...}` and quote identifiers.
  6. *Truncated Delimiter Auto-Closing*: Count open `[` and `{` versus closing delimiters; append missing closing characters in reverse order.
  7. *Parse & Return*: Final `json.loads`. On unrecoverable error, raises `json.JSONDecodeError`.

#### 6. `src/agent_harness/tools/registry.py` (`ToolRegistry`)
- **Responsibility**: Inventory management, schema listing, argument parsing/healing, and concurrency-barrier dispatch.
- **Interface**:
  ```python
  class ToolRegistry:
      def register(self, tool: BaseTool) -> None: ...
      def get(self, name: str) -> BaseTool: ...
      def list_schemas(self) -> list[dict[str, Any]]: ...
      async def execute_call(
          self,
          tool_call_id: str,
          name: str,
          raw_args: str | dict[str, Any],
      ) -> ToolResult: ...
      async def execute_calls(
          self,
          tool_calls: list[dict[str, Any]],
      ) -> list[ToolResult]: ...
  ```
- **Concurrency Barrier Logic**:
  - Checks `is_mutating` across all tool calls in the turn.
  - If **ALL** calls have `is_mutating == False`: dispatches all calls concurrently via `asyncio.gather(*tasks)`.
  - If **ANY** call has `is_mutating == True`: executes all calls sequentially in exact order, establishing a strict execution barrier preventing parallel mutations.

## Design Trade-offs & Alternatives Considered (Design-it-Twice)

| Option | Depth / Seam / Blast Radius | Chosen? | Why Rejected or Kept |
| :--- | :--- | :---: | :--- |
| **A. External JSON Repair Library (`json-repair` / `demjson`)** | Third-party dependency doing regex/heuristic repair. Shallow. | No | Rejected: Introduces external unvetted dependencies violating Zero Bloat principle; adds supply-chain risks and potential C-extension compilation issues. |
| **B. In-Tree Deterministic `JSONRepairEngine`** | Pure Python regex and delimiter balancing pipeline. Deep leverage. | **Yes** | Kept: Standard library only; sub-millisecond execution; zero external dependencies; 100% auditable test coverage. |
| **C. Naive Sequential Tool Execution** | All tools executed in serial while-loop. | No | Rejected: Massive performance bottleneck for multi-file inspection workflows (e.g. 10 file reads take $10 \times T$ instead of $1 \times T$). |
| **D. Concurrency Barrier (`parallel` read vs `serial` mutate)** | Inspects `is_mutating` attribute per tool; chooses `gather` or serial execution. | **Yes** | Kept: Maximizes read throughput while guaranteeing absolute isolation against race conditions on state-mutating actions. |

## Execution & Delivery Planning

### Ordered Milestone Roadmap
- **Milestone 1 (Tool Contract & Result Model)**:
  - Implement `exceptions/tool.py` (`ToolError`).
  - Implement `tools/base.py` (`BaseTool`) and `tools/result.py` (`ToolResult`).
  - Unit tests for `get_schema()` and Pydantic parameter validation (`AC-001`).
- **Milestone 2 (@tool Decorator & FunctionTool Adapter)**:
  - Implement `tools/function_tool.py` (`FunctionTool`).
  - Implement `tools/decorator.py` (`tool` decorator with signature inspection).
  - Unit tests for sync/async functions and parameter extraction (`AC-002`).
- **Milestone 3 (JSON Repair Engine)**:
  - Implement `tools/repair.py` (`JSONRepairEngine`).
  - Unit tests for fence stripping, trailing commas, unquoted keys, and truncated brackets (`AC-003`, `AC-004`, `AC-005`).
- **Milestone 4 (ToolRegistry & Concurrency Barrier)**:
  - Implement `tools/registry.py` (`ToolRegistry`).
  - Unit tests for tool registration, duplicate rejection, and schema listing (`AC-006`).
  - Concurrency tests for parallel non-mutating execution (`AC-007`).
  - Concurrency tests for serial mutating barrier execution (`AC-008`).
- **Milestone 5 (SOLID Architecture & System Verification)**:
  - Export all components in `src/agent_harness/tools/__init__.py`.
  - Automated AST class-per-file audit confirming `LH-003` compliance (`AC-009`).
  - End-to-end integration test with `Agent.prompt()` loop.

### Rollback or Migration
- Modular additive package under `src/agent_harness/tools/`. Rollback is an isolated code revert without database migrations.

### Open Risks & Mitigations
- *Risk*: A tool decorated with `@tool` might define complex nested parameters that fail automatic Pydantic model generation.
- *Mitigation*: Fall back to accepting `parameters_schema` explicitly in `@tool(parameters_schema=CustomModel)`.
