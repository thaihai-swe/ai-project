# Feature Specification: 4.0-filesystem-suite

## Metadata
- Feature: `4.0-filesystem-suite`
- Profile: `Complex`
- Status: `Draft`
- Owner: CoreBase SpecHarness

## Problem Statement
Autonomous AI agents interact with local workspaces by inspecting source code, creating modules, applying surgical edits, and searching file contents across directories. Existing naive filesystem primitives present critical failure modes:
1. **Partial File Corruption**: Direct `open(path, "w")` writes corrupt or truncate files to zero bytes if an agent turn aborts or an exception occurs mid-write.
2. **Context Window Exhaustion**: Unbounded file reads flood model context windows with thousands of tokens without pagination or line numbering references.
3. **Ambiguous String Edits**: Non-unique string replacement blindly substitutes the first match, accidentally corrupting unintended functions or variable declarations.
4. **Noise Directory Crawling**: File discovery tools crawl thousands of irrelevant build and dependency files (`.venv/`, `node_modules/`, `__pycache__/`, `.git/`), degrading tool execution speed and overwhelming model context.

## Outcome
A pure-Python standard library and Pydantic v2 atomic filesystem suite (`ReadTool`, `WriteTool`, `EditTool`, `GlobTool`, `GrepTool`) conforming to `BaseTool`, featuring:
- 1-indexed paginated line-numbered reading.
- Atomic swap file writes via `.tmp.<uuid>`, buffer sync (`os.fsync`), and atomic replacement (`os.replace`).
- Deterministic exact-match code editing enforcing unique matches (`EditTargetNotFoundError`, `AmbiguousEditTargetError`).
- Gitignore-aware and noise-excluding glob traversal.
- Dual-engine content search (`ripgrep` binary with pure-Python crawler fallback).
- Single-class-per-file modular architecture (`LH-003`).

## Scope
- **In scope**:
  - `FEAT-17`: `ReadTool` (`read`) with `file_path`, `offset`, `limit` parameters.
  - `FEAT-18`: `WriteTool` (`write`) with `file_path`, `content` parameters and atomic swap semantics.
  - `FEAT-19`: `EditTool` (`edit`) with `file_path`, `old_string`, `new_string`, `replace_all` parameters.
  - `FEAT-20`: `GlobTool` (`glob`) with `pattern`, `path` parameters and noise directory filtering.
  - `FEAT-21`: `GrepTool` (`grep`) with `pattern`, `path`, `include` parameters and dual-engine execution.
  - Dedicated parameter schemas (`ReadParams`, `WriteParams`, `EditParams`, `GlobParams`, `GrepParams`).
  - Domain exceptions (`EditTargetNotFoundError`, `AmbiguousEditTargetError`).
  - Path canonicalization and workspace root containment hook (`workspace_root`).
- **Out of scope / non-goals**:
  - Third-party wrapper dependencies (no `pathspec`, no external file watchers).
  - Terminal command execution (belongs to Feature Group 3: `FEAT-13`–`FEAT-16`).
  - Git version control operations (belongs to Feature Group 6: `FEAT-27`–`FEAT-30`).
  - Interactive approval prompts (belongs to Feature Group 5: `FEAT-26`).
- **Preserved behavior**:
  - Conforms to `BaseTool` interface and `ToolResult` schemas.
  - Respects `ToolRegistry.execute_calls` concurrency semantics (concurrent read-only operations, serialized mutating operations).

## User Stories & Journeys

### User Story 1 - Safe File Inspection & Paginated Reading (Priority: P1) MVP
- **Description**: An agent needs to inspect sections of source code with line number references to plan edits without overflowing the token budget.
- **Why this priority**: Essential Tier-1 primitive required for any code-inspection or planning step.
- **Independent Test**: Execute `ReadTool.execute` on single-line, multi-line, empty, and out-of-bounds line ranges.
- **Linked ACs**: `AC-001`, `AC-002`

### User Story 2 - Atomic File Creation & Replacement (Priority: P1) MVP
- **Description**: An agent writes a new file or completely replaces an existing file safely so that interrupted operations leave existing files undamaged.
- **Why this priority**: Core safety invariant preventing permanent workspace data loss.
- **Independent Test**: Execute `WriteTool.execute` to write new and existing files, verify parent directory creation, and assert zero corrupt swap files remain on failure.
- **Linked ACs**: `AC-003`, `AC-004`

### User Story 3 - Surgical & Unambiguous Code Editing (Priority: P1) MVP
- **Description**: An agent modifies code by replacing an exact string match, failing loudly if the target is missing or ambiguous.
- **Why this priority**: Essential code-modifying capability preventing silent code corruption from non-unique substitutions.
- **Independent Test**: Execute `EditTool.execute` against unique strings, missing strings, ambiguous strings, and `replace_all=True` operations.
- **Linked ACs**: `AC-005`, `AC-006`, `AC-007`, `AC-008`

### User Story 4 - Noise-Filtered Fast Traversal (Priority: P2)
- **Description**: An agent discovers files matching glob patterns while ignoring dependencies, caches, and git metadata.
- **Why this priority**: Allows efficient project navigation without noise polluting context.
- **Independent Test**: Execute `GlobTool.execute` on a directory structure containing `.git`, `.venv`, `__pycache__`, and `.gitignore` entries.
- **Linked ACs**: `AC-009`

### User Story 5 - Dual-Engine Content Search (Priority: P2)
- **Description**: An agent searches for regex patterns across files and receives formatted lines (`path:line_number:content`), using `ripgrep` when installed and falling back to Python.
- **Why this priority**: Allows locating symbols and occurrences across multiple files quickly.
- **Independent Test**: Execute `GrepTool.execute` with `rg` present and with `rg` disabled (testing Python crawler fallback).
- **Linked ACs**: `AC-010`

### User Story 6 - Registry Concurrency & Architecture Conformance (Priority: P2)
- **Description**: Filesystem tools integrate cleanly into `ToolRegistry`, correctly configuring concurrency flags and single-class-per-file modularity.
- **Why this priority**: Ensures seamless agent loop dispatch and repo architecture health.
- **Independent Test**: Mount all five tools into `ToolRegistry` and verify AST architecture tests pass.
- **Linked ACs**: `AC-011`, `AC-012`

## Acceptance Criteria

- `AC-001`: `ReadTool` returns 1-indexed line-numbered text formatted as `f"{line_no}: {line}"` matching UTF-8 text, starting at `offset` (default 1) up to `limit` lines (default 2000).  
  *Verification:* `uv run --extra dev pytest tests/test_tools/test_read.py -k test_read_pagination`

- `AC-002`: `ReadTool` handles boundary conditions deterministically: empty files return an empty string, offsets beyond EOF return an empty string, non-existent files return `ToolResult(is_error=True)` with clear error explanation, and binary files return `ToolResult(is_error=True)`.  
  *Verification:* `uv run --extra dev pytest tests/test_tools/test_read.py -k test_read_edge_cases`

- `AC-003`: `WriteTool` writes file contents atomically using a hidden sibling swap file `.tmp.<uuid>` in the target directory, flushing buffers to disk via `os.fsync` and replacing the target file via `os.replace`, auto-creating missing parent directories.  
  *Verification:* `uv run --extra dev pytest tests/test_tools/test_write.py -k test_atomic_write_success`

- `AC-004`: `WriteTool` guarantees write failure isolation: if disk write, flush, or replace fails or is interrupted, no temporary `.tmp.*` files remain on disk and the original target file content remains intact and uncorrupted.  
  *Verification:* `uv run --extra dev pytest tests/test_tools/test_write.py -k test_atomic_write_failure_cleanup`

- `AC-005`: `EditTool` performs exact unique-string replacement when `old_string` matches exactly once in the file, atomically replacing the content and returning a success message.  
  *Verification:* `uv run --extra dev pytest tests/test_tools/test_edit.py -k test_edit_unique_match`

- `AC-006`: `EditTool` raises `EditTargetNotFoundError` and returns `ToolResult(is_error=True)` when `old_string` is not present anywhere in the target file.  
  *Verification:* `uv run --extra dev pytest tests/test_tools/test_edit.py -k test_edit_target_not_found`

- `AC-007`: `EditTool` raises `AmbiguousEditTargetError` and returns `ToolResult(is_error=True)` including the occurrence count when `old_string` appears multiple times and `replace_all=False`.  
  *Verification:* `uv run --extra dev pytest tests/test_tools/test_edit.py -k test_edit_ambiguous_target`

- `AC-008`: `EditTool` replaces all occurrences of `old_string` with `new_string` when `replace_all=True` and returns the count of replaced instances.  
  *Verification:* `uv run --extra dev pytest tests/test_tools/test_edit.py -k test_edit_replace_all`

- `AC-009`: `GlobTool` recursively traverses directories matching the glob `pattern` relative to `path`, automatically filtering `.git/`, `node_modules/`, `__pycache__/`, `.venv/`, `.pytest_cache/`, repository `.gitignore` entries, and custom harness rules from `.agent-harness/.agentignore`, returning deterministically sorted relative paths.  
  *Verification:* `uv run --extra dev pytest tests/test_tools/test_glob.py -k test_glob_filtering`

- `AC-010`: `GrepTool` searches text files matching regex `pattern` (optionally filtered by `include` glob), executes system `ripgrep` (`rg`) if available or falls back to Python regex crawler, respects built-in directory ignores, `.gitignore`, and `.agent-harness/.agentignore`, and returns matches formatted as `path:line_number:content`.  
  *Verification:* `uv run --extra dev pytest tests/test_tools/test_grep.py -k test_grep_dual_engine`

- `AC-011`: All 5 tools inherit from `BaseTool`, declare valid Pydantic parameter schemas, and specify accurate mutation properties: `ReadTool`, `GlobTool`, `GrepTool` declare `is_mutating=False`; `WriteTool`, `EditTool` declare `is_mutating=True`. When executed via `ToolRegistry.execute_calls`, read-only tools run concurrently and mutating tools serialize.  
  *Verification:* `uv run --extra dev pytest tests/test_tools/test_filesystem_integration.py -k test_registry_concurrency`

- `AC-012`: All newly created modules in `src/agent_harness/tools/filesystem/` adhere to `LH-003` single-class-per-file modularity and pass AST verification.  
  *Verification:* `uv run --extra dev pytest tests/test_tools/test_architecture.py`

## Non-Functional Requirements (NFRs)
- **NFR-1 (I/O Latency Budget)**: Atomic write and paginated read operations execute with $< 5\text{ ms}$ overhead for typical source files ($< 1\text{ MB}$). Linked ACs: `AC-001`, `AC-003`.
- **NFR-2 (Zero Partial Writes Guarantee)**: An interrupted or failing write operation must leave 0 byte change on existing files and leave 0 temporary swap files on disk. Linked ACs: `AC-003`, `AC-004`.
- **NFR-3 (Zero External Dependencies)**: Filesystem suite requires strictly Python standard library + Pydantic v2 with no 3rd-party filesystem or git libraries. Linked ACs: `AC-009`, `AC-010`, `AC-012`.
- **NFR-4 (Architecture & Typing Invariants)**: Strict single-class-per-file layout (`LH-003`) and 100% clean typing under `mypy --strict`. Linked ACs: `AC-011`, `AC-012`.

## Constraints and Risk
- **Constraints**:
  - Python standard library only (`pathlib`, `os`, `uuid`, `re`, `shutil`, `subprocess`, `fnmatch`).
  - Temporary swap file must be created inside `file_path.parent` to avoid cross-device `EXDEV` invalid cross-link errors on POSIX filesystems.
  - Pure-Python crawler fallback for `grep` must handle binary files gracefully without crashing on UnicodeDecodeError.
- **Dependencies/touchpoints**:
  - `src/agent_harness/tools/base.py` (`BaseTool`)
  - `src/agent_harness/tools/result.py` (`ToolResult`)
  - `src/agent_harness/tools/registry.py` (`ToolRegistry`)
  - `src/agent_harness/tools/__init__.py`
- **Risks and mitigations**:
  - *Risk:* Concurrent writes to the same file could overwrite each other. *Mitigation:* `ToolRegistry` enforces sequential execution behind a barrier for mutating tools (`is_mutating=True`), and atomic `.tmp.<uuid>` swap prevents corrupted interleaved writes.
  - *Risk:* Symlink loops or deep recursion in `glob`/`grep`. *Mitigation:* Ignore engine avoids following circular symlinks and ignores standard cache/dependency folders.
- **Open questions**: None.

## Decisions
- **Locked decisions**:
  - Delivery Profile: `Complex`.
  - Subpackage layout: `src/agent_harness/tools/filesystem/` with single-class-per-file modularity (`LH-003`).
  - Atomic swap: hidden sibling `.tmp.<uuid>` file in target parent directory, buffer `os.fsync`, and atomic `os.replace`.
  - String editing: exact substring match with uniqueness assertion, raising `EditTargetNotFoundError` and `AmbiguousEditTargetError` if violated.
  - Dual-engine grep: inspects system PATH for `rg`, falls back to pure Python crawler.
  - Ignore engine hierarchy: unconditional defaults (`.git`, `node_modules`, etc.) + `.gitignore` + custom `.agent-harness/.agentignore` + programmatic `custom_patterns`.
- **Related ADRs**:
  - `ADR-0010`: Dynamic and lazy tool and skill loading.
