# Implementation Plan: 4.0-filesystem-suite

## Metadata
- Feature/profile: `4.0-filesystem-suite` / `Complex`
- Spec approved date: 2026-10-01
- Status: `Planning`

## Technical Context
- Language/Version: Python 3.11+
- Primary Dependencies: Python Standard Library (`pathlib`, `os`, `uuid`, `re`, `shutil`, `subprocess`, `fnmatch`), `pydantic>=2.0.0`
- Storage/Data: Local POSIX filesystem (atomic swap files `.tmp.<uuid>`, `.gitignore` parsing)
- Target Platform: Cross-platform POSIX (Linux, macOS) & Windows-compatible filesystem semantics
- Performance Goals:
  - Atomic write and paginated read overhead $< 5\text{ ms}$ for files $< 1\text{ MB}$.
  - Sub-0.1s regex crawling for medium repositories (< 50,000 LOC) with `rg` or Python fallback.
  - Zero memory bloat: paginated reads stream or slice lines on demand.
- Key Constraints:
  - Strictly zero 3rd-party dependencies beyond Pydantic v2 (no `pathspec`, no external file watchers).
  - Strict compliance with `LH-003` (single-class-per-file modularity across `src/agent_harness/`).
  - Atomic rename must occur in target file's parent directory to avoid POSIX `EXDEV` cross-device link errors.

## Constraints
- Non-goals:
  - Subprocess shell execution (`bash` belongs to Feature Group 3).
  - Git commit, staging, or branch operations (belongs to Feature Group 6).
  - Approval prompting or UI dialogs (belongs to Feature Group 5).
- Security/trust boundaries:
  - Path canonicalization via `os.path.realpath()`.
  - Optional `workspace_root` containment hook allowing callers to anchor filesystem operations.
  - Binary file detection on read/grep to prevent memory exhaustion and terminal corruption.
- Preserved behavior:
  - Full adherence to `BaseTool` contract (`get_schema()`, `execute()`).
  - `ToolRegistry.execute_calls` concurrency guarantees: non-mutating tools (`read`, `glob`, `grep`) run concurrently via `asyncio.gather`; mutating tools (`write`, `edit`) serialize behind barrier.

## Approach

### Architecture & Module Map
The filesystem suite is organized under `src/agent_harness/tools/filesystem/`, maintaining 100% single-class-per-file modularity (`LH-003`):

1. **Domain Exceptions**:
   - `src/agent_harness/tools/filesystem/edit_target_not_found_error.py`: `EditTargetNotFoundError(ValueError)`
   - `src/agent_harness/tools/filesystem/ambiguous_edit_target_error.py`: `AmbiguousEditTargetError(ValueError)`

2. **Ignore Engine**:
   - `src/agent_harness/tools/filesystem/ignore_filter.py`: `PathIgnoreFilter`
     - Handles default noise folders (`.git`, `node_modules`, `__pycache__`, `.venv`, `.pytest_cache`, `.ruff_cache`, `.mypy_cache`, `.DS_Store`).
     - Reads and parses repository `.gitignore` if present.
     - Reads and parses custom `.agent-harness/.agentignore` if present.
     - Accepts optional programmatic `custom_patterns: list[str] | None = None`.

3. **Read Primitive (`FEAT-17`)**:
   - `src/agent_harness/tools/filesystem/read_params.py`: `ReadParams(BaseModel)`
     - Schema: `file_path: str`, `offset: int = 1`, `limit: int = 2000`.
   - `src/agent_harness/tools/filesystem/read.py`: `ReadTool(BaseTool)`
     - `is_mutating = False`.
     - Validates path, binary check, slices lines `[offset - 1 : offset - 1 + limit]`, formats as `f"{line_no}: {line}"`.

4. **Atomic Write Primitive (`FEAT-18`)**:
   - `src/agent_harness/tools/filesystem/write_params.py`: `WriteParams(BaseModel)`
     - Schema: `file_path: str`, `content: str`.
   - `src/agent_harness/tools/filesystem/write.py`: `WriteTool(BaseTool)`
     - `is_mutating = True`.
     - Parent directory auto-creation (`mkdir(parents=True, exist_ok=True)`).
     - Hidden sibling temporary swap file `.tmp.<uuid>`.
     - Buffer flush & sync (`os.fsync(f.fileno())`).
     - Atomic replacement (`os.replace(temp_file, target_path)`).
     - Try/finally cleanup of orphan temporary swap file on failure.

5. **Exact-Match Edit Primitive (`FEAT-19`)**:
   - `src/agent_harness/tools/filesystem/edit_params.py`: `EditParams(BaseModel)`
     - Schema: `file_path: str`, `old_string: str`, `new_string: str`, `replace_all: bool = False`.
   - `src/agent_harness/tools/filesystem/edit.py`: `EditTool(BaseTool)`
     - `is_mutating = True`.
     - Validates match count: 0 matches -> `EditTargetNotFoundError`; >1 matches & not `replace_all` -> `AmbiguousEditTargetError`.
     - Atomically swaps replacement using internal swap writer semantics.

6. **Fast Traversal Primitive (`FEAT-20`)**:
   - `src/agent_harness/tools/filesystem/glob_params.py`: `GlobParams(BaseModel)`
     - Schema: `pattern: str`, `path: str = "."`.
   - `src/agent_harness/tools/filesystem/glob.py`: `GlobTool(BaseTool)`
     - `is_mutating = False`.
     - Traverses directory, applies `PathIgnoreFilter`, matches `pattern`, returns sorted relative paths.

7. **Dual-Engine Search Primitive (`FEAT-21`)**:
   - `src/agent_harness/tools/filesystem/grep_params.py`: `GrepParams(BaseModel)`
     - Schema: `pattern: str`, `path: str = "."`, `include: str | None = None`.
   - `src/agent_harness/tools/filesystem/grep.py`: `GrepTool(BaseTool)`
     - `is_mutating = False`.
     - Probes `shutil.which("rg")`: executes `rg` subprocess if present, falls back to Python regex crawler.
     - Formats output as `f"{path}:{line_no}:{line_content}"`.

8. **Package Exports**:
   - `src/agent_harness/tools/filesystem/__init__.py`: Re-exports all filesystem tools, schemas, and exceptions.
   - `src/agent_harness/tools/__init__.py`: Re-exports `ReadTool`, `WriteTool`, `EditTool`, `GlobTool`, `GrepTool`, `EditTargetNotFoundError`, `AmbiguousEditTargetError`.

### Public Seams & Test Surfaces
- All tools are tested through their public `execute(**kwargs)` interface and constructor parameters.
- `ToolRegistry` integration tests observe concurrency serialization and parallelism through `execute_calls()`.
- Error conditions are verified by inspecting `ToolResult(is_error=True, result="...")`.

## Alternatives Considered

| Option | Depth / seam / blast radius | Chosen? | Why rejected or kept |
| --- | --- | --- | --- |
| **Option A (Chosen): Dedicated `filesystem/` package with single-class files** | Deep module; hides swap files, fsync, gitignore parsing, and ripgrep fallback behind standard `BaseTool` seams. | **Yes** | Fully complies with `LH-003`, clean separation of concerns, zero architectural leaks. |
| **Option B: Monolithic `file_tools.py` in `tools/`** | Shallow modules; mixes mutating and read-only primitives in one 500+ line file. | No | Violates `LH-003` single-class-per-file constraint; fails repository AST linter. |
| **Option C: In-place direct write (`open(path, 'w')`)** | Minimal code; no swap file. | No | Unacceptable risk of file corruption and 0-byte truncation on interrupted agent turns. Violates `NFR-2`. |
| **Option D: External `pathspec` dependency** | Off-the-shelf gitignore engine. | No | Introduces 3rd-party dependency contrary to project policy of pure stdlib. |

## Complexity Tracking

| Violation / Shortcut | Why Needed | Simpler Alternative Rejected Because |
| --- | --- | --- |
| Hidden sibling swap file `.tmp.<uuid>` | Required to guarantee atomic replacement and prevent data loss on interrupted turns. | Direct `open(path, "w")` leaves corrupt or zero-byte files on crash/interruption. |
| Dual-engine search (`rg` + Python fallback) | Required to guarantee performance on large repos while maintaining 100% functionality in environments without `rg`. | Python-only search is slow on large trees; `rg`-only fails in minimal runtime environments. |

## Delivery
- **Milestone 1**: Foundation & Exceptions (`EditTargetNotFoundError`, `AmbiguousEditTargetError`, `PathIgnoreFilter`).
- **Milestone 2**: Read & Atomic Write Primitives (`ReadTool`, `WriteTool`).
- **Milestone 3**: Exact-Match Code Editor (`EditTool`).
- **Milestone 4**: Fast Traversal & Dual-Engine Search (`GlobTool`, `GrepTool`).
- **Milestone 5**: Registry Integration, Re-exports & AST Architecture Verification.

Next step: execute `/spec-tasks` to build the executable task graph.
