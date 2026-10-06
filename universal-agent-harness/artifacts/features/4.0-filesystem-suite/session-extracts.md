# Session Extracts: 4.0-filesystem-suite

<!-- triaged: true, date: 2026-10-06 -->

## Candidates

None pending.

## Triaged Candidates

- [PROMOTED] Sibling swap file write pattern: creating `.tmp.<uuid>` in the target's parent directory (`path.parent`), flushing buffers via `os.fsync`, and replacing target via `os.replace` eliminates POSIX `EXDEV` cross-filesystem errors while guaranteeing atomic write failure isolation.
  - Triage notes: Promoted to `corebase-specharness/memories/domain/patterns.md` under "Atomic Sibling Swap File Writer".
- [PROMOTED] Multi-tier standard-library ignore filter (`PathIgnoreFilter`): evaluating built-in VCS defaults, repository `.gitignore`, `.agent-harness/.agentignore`, and custom patterns using standard library `fnmatch` and regex removes third-party dependencies while suppressing directory noise deterministically.
  - Triage notes: Promoted to `corebase-specharness/memories/domain/patterns.md` under "Multi-Tier Standard-Library Path Noise Filter".
- [PROMOTED] Exact-match unique substring editing: enforcing strict uniqueness before replacing code prevents ambiguous refactorings and returns structured domain exceptions (`EditTargetNotFoundError`, `AmbiguousEditTargetError`) that guide agent self-correction.
  - Triage notes: Promoted to `corebase-specharness/memories/domain/patterns.md` under "Exact-Match Surgical Code Refactoring".

## Post-Ship Sync

- **Status**: Completed
- **Date**: 2026-10-06
- **Summary**:
  - Promoted Atomic Sibling Swap File Writer, Multi-Tier Standard-Library Path Noise Filter, and Exact-Match Surgical Code Refactoring patterns into `corebase-specharness/memories/domain/patterns.md`.
