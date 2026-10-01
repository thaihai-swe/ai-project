# Session Extracts: 1.0-engine-core

<!-- triaged: true, date: 2026-10-01 -->

## Candidates

- [PROMOTED -> LH-003] Enforce SOLID single-class-per-file modular architecture across Python packages, keeping `__init__.py` purely for public re-exports and discriminated unions.
- [PROMOTED -> LH-004] Configure mechanical verification gates using workspace virtualenv binaries (`.venv/bin/...`) to avoid system Python environment collisions.
- [CLOSED] Deterministic scriptable `MockLLMProvider` ensures zero API token spend and sub-second CI validation for all agent loop tests (captured in `project-constraints.md`).

## Post-Ship Sync

- **Status**: Completed (synced to `learned-heuristics.md`)
- **Candidates**:
  - Promoted `LH-003` (single-class-per-file) and `LH-004` (virtualenv verification gates) to `corebase-specharness/memories/repo/learned-heuristics.md`.
  - Skills and policies updated in `skills/spec-plan/`, `code-design.md`, and `project-constraints.md`.
