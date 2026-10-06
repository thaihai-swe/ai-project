# Tasks: 4.0-filesystem-suite

## Metadata

- Feature/profile: `4.0-filesystem-suite` / `Complex`
- Plan approved date: 2026-10-01

## Implementation Strategy

- Strategy: MVP-first
- Reason: Foundational error types and ignore engine come first, followed by core P1 mutating and reading primitives (`read`, `write`, `edit`), then P2 search tools (`glob`, `grep`), concluding with registry integration and AST architecture gates.

## Task Contract

Each task must include an ID, target, linked `AC-*`, action, and proof. Use `[P]` only for genuinely independent work. Tasks are the single executable checklist and source of machine-controlled status.

## Tasks

### Phase 1: Setup & Foundational Engine

- Goal: Implement domain exception models and the multi-tier `PathIgnoreFilter` engine.
- Entry proof: `uv run --extra dev pytest tests/test_tools/test_ignore_filter.py` fails (module not found).
- Exit proof: `uv run --extra dev pytest tests/test_tools/test_ignore_filter.py` passes with 100% coverage.

- [x] T-001 [P] Implement domain exceptions and PathIgnoreFilter
  Status: Done
  - Covers: `AC-009`, `AC-010`
  - Depends on:
  - Files:
    - `src/agent_harness/tools/filesystem/edit_target_not_found_error.py`
    - `src/agent_harness/tools/filesystem/ambiguous_edit_target_error.py`
    - `src/agent_harness/tools/filesystem/ignore_filter.py`
    - `tests/test_tools/test_ignore_filter.py`
  - Proof: `uv run --extra dev pytest tests/test_tools/test_ignore_filter.py`
  - Evidence:

### Phase 2: User Story 1 — Paginated File Inspection (Priority: P1) MVP

- Goal: Implement `ReadTool` with 1-indexed line-numbered pagination, boundary checks, and binary file protection.
- Entry proof: `uv run --extra dev pytest tests/test_tools/test_read.py` fails (module not found).
- Exit proof: `uv run --extra dev pytest tests/test_tools/test_read.py` passes.
  Validation evidence: PathIgnoreFilter, EditTargetNotFoundError, AmbiguousEditTargetError implemented and validated; 8/8 tests passed in tests/test_tools/test_ignore_filter.py; 70/70 total suite passed


- [x] T-002 [P] Implement ReadParams and ReadTool
  Status: Done
  - Covers: `AC-001`, `AC-002`
  - Depends on:
  - Files:
    - `src/agent_harness/tools/filesystem/read_params.py`
    - `src/agent_harness/tools/filesystem/read.py`
    - `tests/test_tools/test_read.py`
  - Proof: `uv run --extra dev pytest tests/test_tools/test_read.py`
  - Evidence:

### Phase 3: User Story 2 — Atomic File Writing (Priority: P1) MVP

- Goal: Implement `WriteTool` using `.tmp.<uuid>` swap files, `os.fsync`, and atomic `os.replace` with zero partial-write risk.
- Entry proof: `uv run --extra dev pytest tests/test_tools/test_write.py` fails (module not found).
- Exit proof: `uv run --extra dev pytest tests/test_tools/test_write.py` passes.
  Validation evidence: ReadParams and ReadTool implemented with 1-indexed line formatting, pagination, boundary handling, and binary protection; 9/9 tests passed in tests/test_tools/test_read.py; 79/79 total suite passed


- [x] T-003 [P] Implement WriteParams and WriteTool
  Status: Done
  - Covers: `AC-003`, `AC-004`
  - Depends on:
  - Files:
    - `src/agent_harness/tools/filesystem/write_params.py`
    - `src/agent_harness/tools/filesystem/write.py`
    - `tests/test_tools/test_write.py`
  - Proof: `uv run --extra dev pytest tests/test_tools/test_write.py`
  - Evidence:

### Phase 4: User Story 3 — Surgical Code Editing (Priority: P1) MVP

- Goal: Implement `EditTool` enforcing unique substring matches, atomic replacement, and replace-all support.
- Entry proof: `uv run --extra dev pytest tests/test_tools/test_edit.py` fails (module not found).
- Exit proof: `uv run --extra dev pytest tests/test_tools/test_edit.py` passes.
  Validation evidence: WriteParams and WriteTool implemented with atomic swap files, os.fsync, failure isolation, and directory creation; 7/7 tests passed in tests/test_tools/test_write.py; 86/86 total suite passed


- [x] T-004 Implement EditParams and EditTool
  Status: Done
  - Covers: `AC-005`, `AC-006`, `AC-007`, `AC-008`
  - Depends on: `T-001`, `T-003`
  - Files:
    - `src/agent_harness/tools/filesystem/edit_params.py`
    - `src/agent_harness/tools/filesystem/edit.py`
    - `tests/test_tools/test_edit.py`
  - Proof: `uv run --extra dev pytest tests/test_tools/test_edit.py`
  - Evidence:

### Phase 5: User Story 4 & 5 — Noise-Filtered Traversal and Search (Priority: P2)

- Goal: Implement fast globbing and dual-engine grep search honoring ignore hierarchy.
- Entry proof: `uv run --extra dev pytest tests/test_tools/test_glob.py tests/test_tools/test_grep.py` fails.
- Exit proof: `uv run --extra dev pytest tests/test_tools/test_glob.py tests/test_tools/test_grep.py` passes.
  Validation evidence: EditParams and EditTool implemented with unique match enforcement, EditTargetNotFoundError, AmbiguousEditTargetError, replace_all, and atomic swap commits; 7/7 tests passed in tests/test_tools/test_edit.py; 93/93 total suite passed


- [x] T-005 [P] Implement GlobParams and GlobTool
  Status: Done
  - Covers: `AC-009`
  - Depends on: `T-001`
  - Files:
    - `src/agent_harness/tools/filesystem/glob_params.py`
    - `src/agent_harness/tools/filesystem/glob.py`
    - `tests/test_tools/test_glob.py`
  - Proof: `uv run --extra dev pytest tests/test_tools/test_glob.py`
  - Evidence:
  Validation evidence: GlobParams and GlobTool implemented with PathIgnoreFilter noise suppression, workspace containment, deterministic alphabetical sorting; 6/6 tests passed in tests/test_tools/test_glob.py; 99/99 total suite passed


- [x] T-006 [P] Implement GrepParams and GrepTool
  Status: Done
  - Covers: `AC-010`
  - Depends on: `T-001`
  - Files:
    - `src/agent_harness/tools/filesystem/grep_params.py`
    - `src/agent_harness/tools/filesystem/grep.py`
    - `tests/test_tools/test_grep.py`
  - Proof: `uv run --extra dev pytest tests/test_tools/test_grep.py`
  - Evidence:

### Phase 6: Registry Integration & Architectural Conformance (Priority: P2)

- Goal: Re-export all filesystem tools in `tools/__init__.py`, verify `ToolRegistry` concurrency execution, and pass single-class-per-file AST checks.
- Entry proof: `uv run --extra dev pytest tests/test_tools/test_filesystem_integration.py` fails (not yet implemented).
- Exit proof: `uv run --extra dev pytest tests/test_tools/test_filesystem_integration.py tests/test_tools/test_architecture.py` passes.
  Validation evidence: GrepParams and GrepTool implemented with ripgrep acceleration and Python fallback, ignore suppression, include globs; 6/6 tests passed in tests/test_tools/test_grep.py; 105/105 total suite passed


- [x] T-007 Re-export symbols, verify registry concurrency, and validate AST modularity
  Status: Done
  - Covers: `AC-011`, `AC-012`
  - Depends on: `T-002`, `T-003`, `T-004`, `T-005`, `T-006`
  - Files:
    - `src/agent_harness/tools/filesystem/__init__.py`
    - `src/agent_harness/tools/__init__.py`
    - `tests/test_tools/test_filesystem_integration.py`
    - `tests/test_tools/test_architecture.py`
  - Proof: `uv run --extra dev pytest tests/test_tools/test_filesystem_integration.py tests/test_tools/test_architecture.py`
  - Evidence:

## Resume Notes

- Next recommended task: T-001
  Validation evidence: Re-exported all filesystem suite components from agent_harness.tools and agent_harness.tools.filesystem; verified registry concurrency and end-to-end integration (AC-011); verified AST single-class-per-file modularity across the repository (AC-012); 109/109 total test suite passing

