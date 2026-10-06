# Learned Heuristics

## Purpose

Append-only ledger of evidence-backed operational heuristics discovered during feature delivery and debugging in this repository. Managed via `/context-memory`.

## Entry Template

<!--
### LH-<NNN>: <Concise Rule Title>
- **Trigger:** <When does this heuristic apply?>
- **Rule:** <Concrete rule or guidance to follow>
- **Evidence:** <Observable failure or feature experience that proved this>
-->

## Heuristics

### LH-001: Task validation proof must be machine-verifiable
- **Trigger:** Defining completion criteria in `tasks.md` or verifying feature implementation.
- **Rule:** Every task must specify a concrete command or test file that runs and exits 0 as its validation proof, rather than subjective text.
- **Evidence:** Subjective or unexecutable proof criteria lead to missed edge cases and unverified completions.

### LH-002: Isolate regression with a focused test before fixing
- **Trigger:** Investigating a bug or regression report.
- **Rule:** Write a failing test reproducing the exact defect before modifying production code; verify the test passes once fixed.
- **Evidence:** Speculative fixes without reproduction tests frequently introduce secondary regressions or mask root causes.

### LH-003: Enforce single-class-per-file modular architecture
- **Trigger:** Designing and implementing Python modules and packages in `agent-harness`.
- **Rule:** Every non-init `.py` file must define at most one class. Split multi-class domains into package directories with individual single-class files and re-export public classes in `__init__.py`.
- **Evidence:** Discovered during `1.0-engine-core` delivery where monolithic files coupled distinct event types; refactoring to single-class-per-file simplified unit testing and ensured strict SOLID compliance without breaking public import contracts.

### LH-004: Configure verification gates with workspace virtualenv binaries
- **Trigger:** Configuring mechanical gates (`pytest`, `ruff`, `mypy`) in `harness-config.yaml`.
- **Rule:** Use explicit workspace virtualenv paths (e.g. `[".venv/bin/pytest", "tests/"]`) to target project-specific packages and avoid unmanaged system-wide tool collisions.
- **Evidence:** In `1.0-engine-core`, bare tool commands failed initially because system Python lacked dev dependencies, whereas `.venv` had `pydantic`, `pytest`, `ruff`, and `mypy` installed.

### LH-005: Atomic swap files must reside in target parent directory
- **Trigger:** Writing files to disk atomically where swap files are created before renaming.
- **Rule:** Always create the temporary swap file `.tmp.<uuid>` inside the target file's parent directory (`path.parent`), flush buffers with `os.fsync`, and replace with `os.replace`. Never place temporary swap files in `/tmp` or system temporary directories when replacing target files.
- **Evidence:** In POSIX environments and containerized volumes, `/tmp` often resides on a separate filesystem or `tmpfs` partition. Calling `os.replace` across distinct filesystem boundaries raises `OSError: [Errno 18] Invalid cross-device link` (`EXDEV`). Placing swap files in `path.parent` guarantees atomic same-filesystem replacement.

