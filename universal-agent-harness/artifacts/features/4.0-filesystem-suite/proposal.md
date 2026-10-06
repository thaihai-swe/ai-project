# Feature Proposal: 4.0-filesystem-suite

## Metadata
- Feature slug: `4.0-filesystem-suite`
- Profile: `Complex`
- Date / owner: 2026-10-01 / CoreBase SpecHarness

## Problem & Outcome
- Problem statement:
  Autonomous agent loops require direct filesystem manipulation ("The Hands") to inspect code, author files, apply surgical edits, and search large codebases. Naive implementations risk corrupting files during interrupted turns (partial writes), breaking token budgets on large file reads, ambiguous string replacements corrupting source code, and crawling noise directories (`.venv`, `node_modules`, `.git`).
- Desired observable outcome:
  A robust, pure-Python standard library + Pydantic v2 atomic filesystem suite consisting of 5 Tier-1 tools (`read`, `write`, `edit`, `glob`, `grep`) implementing atomic swap file safety (`.tmp.<uuid>` + `os.fsync` + `os.replace`), 1-indexed paginated line-numbering, unique-match code editing, gitignore-aware filtering, and dual-engine regex search (`ripgrep` binary with Python crawler fallback).
- Non-goals:
  - Third-party wrapper dependencies (e.g. `pathspec`, `watchdog`).
  - Terminal subprocess execution (`bash` belongs to Feature Group 3: `FEAT-13`–`FEAT-16`).
  - Git commit/branch operations (`git_*` belongs to Feature Group 6: `FEAT-27`–`FEAT-30`).
  - Interactive approval broker UI (`ApprovalBroker` belongs to Feature Group 5: `FEAT-26`).

## Proposed Approach
- High-level architecture / public seams:
  - Domain subpackage `src/agent_harness/tools/filesystem/`:
    - `read.py` & `read_params.py`: `ReadTool` (`is_mutating=False`, paginated 1-indexed output `n: content`).
    - `write.py` & `write_params.py`: `WriteTool` (`is_mutating=True`, atomic `.tmp.<uuid>` swap with `os.fsync`).
    - `edit.py` & `edit_params.py`: `EditTool` (`is_mutating=True`, unique-match replacement with `EditTargetNotFoundError` and `AmbiguousEditTargetError`).
    - `glob.py` & `glob_params.py`: `GlobTool` (`is_mutating=False`, recursive traversal filtering noise & `.gitignore`).
    - `grep.py` & `grep_params.py`: `GrepTool` (`is_mutating=False`, `ripgrep` subprocess or Python crawler fallback).
    - `exceptions.py`: Dedicated domain exceptions (`EditTargetNotFoundError`, `AmbiguousEditTargetError`).
    - `ignore_filter.py`: Standard library gitignore & default folder filter engine (`PathIgnoreFilter`) supporting `.gitignore` and `.agent-harness/.agentignore`.
  - Re-exports in `src/agent_harness/tools/__init__.py`.
  - All tools accept optional `workspace_root: Path | None = None` and resolve paths via `os.path.realpath()`.

- Alternatives rejected and why (Design-it-Twice comparison):
  - *Alternative 1: In-place direct file writing (`open(path, "w")`)*  
    Rejected. If the agent turn is canceled, power is lost, or an unhandled exception occurs mid-write, the target file is left in a truncated or zero-byte state. Atomic swap file via `.tmp.<uuid>` + `os.fsync` + `os.replace` guarantees that either the new file is committed completely or the original remains untouched.
  - *Alternative 2: External `pathspec` library for gitignore parsing*  
    Rejected. Violates repository policy of zero unnecessary dependencies. A focused standard library glob and prefix matching module cleanly handles standard development exclusions (`.git`, `node_modules`, `__pycache__`, `.venv`, `.pytest_cache`) and root `.gitignore` pattern parsing without adding external wheels.
  - *Alternative 3: Python-only grep or Ripgrep-only grep*  
    Rejected. Ripgrep-only fails on environments without `rg` pre-installed (e.g. minimal Docker containers, locked CI). Python-only fails performance budgets on large multi-megabyte repositories. The dual-engine approach probes `shutil.which("rg")` and falls back dynamically.

- Preserved behavior:
  - Conforms to existing `BaseTool` abstract interface.
  - Integrates with `ToolRegistry` concurrency barriers: non-mutating tools (`read`, `glob`, `grep`) execute concurrently via `asyncio.gather`; mutating tools (`write`, `edit`) execute sequentially behind barriers.
  - Output formats match PRD specifications (`path:line_number:content` for `grep`, `line_no: content` for `read`).

## Risks & Dependencies
- Component dependencies:
  - Python standard library (`pathlib`, `os`, `uuid`, `re`, `shutil`, `subprocess`, `fnmatch`).
  - `pydantic.BaseModel` for tool parameters schemas.
  - `agent_harness.tools.base.BaseTool` and `agent_harness.tools.result.ToolResult`.
- Security & boundary risks:
  - Cross-device atomic rename failures if `.tmp` is placed in `/tmp` instead of the target file's parent directory. *Mitigation:* Temporary swap file is strictly created in the target file's immediate directory (`path.parent`).
  - Accidental leakage of binary file contents blowing LLM token limits. *Mitigation:* `ReadTool` inspects for binary content (null bytes / decode errors) and aborts cleanly.
- Open questions: None (settled in clarification frontier).

## Disposition
- Approval decision: `Approved`
- Next skill/action: `/spec-plan`
