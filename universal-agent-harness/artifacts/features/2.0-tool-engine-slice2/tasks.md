# Tasks

## Metadata

- Feature/profile: `2.0-tool-engine-slice2` / `Complex`
- Plan approved date: 2026-10-06

## Implementation Strategy

- Strategy: Incremental
- Reason: Foundational catalog inventory and search scoring must be verified before progressive mounting in the registry; meta-tool discovery and schema diffing build on top of these verified primitives before full system integration and architectural verification.

## Task Contract

Each task must include an ID (`T-NNN`), target path, linked `AC-*`, action, entry proof, and exit proof command. Tasks are the single executable checklist and source of machine-controlled status.

## Tasks

### Phase 1: Tool Catalog & Search Scoring

- [x] T-001 Tool Catalog — Implement ToolCatalog deferred inventory and weighted relevance search scoring
  Status: Done
  - Covers: `AC-001`, `AC-003`, `AC-010`
  - Depends on:
  - Proof: `uv run --extra dev pytest tests/test_tools/test_catalog.py -v`
  - Evidence: PASSED 5/5 tests in tests/test_tools/test_catalog.py; search latency 0.08ms (<5.0ms SLA); verified AC-001, AC-003, AC-010

### Phase 2: Registry Progressive Disclosure & Eviction

- [x] T-002 Registry Progressive Tiers — Extend ToolRegistry with progressive mounting, unmounting, and Tier-2 eviction
  Status: Done
  - Covers: `AC-001`, `AC-002`, `AC-007`, `AC-008`
  - Depends on: T-001
  - Proof: `uv run --extra dev pytest tests/test_tools/test_registry_slice2.py -v`
  - Evidence: PASSED 3/3 tests in tests/test_tools/test_registry_slice2.py; verified AC-001, AC-002, AC-007, AC-008

### Phase 3: Dynamic Discovery Meta-Tool

- [x] T-003 Tool Search Meta-Tool — Implement ToolSearchParams schema and ToolSearchTool auto-mounting meta-tool
  Status: Done
  - Covers: `AC-004`, `AC-005`
  - Depends on: T-001, T-002
  - Proof: `uv run --extra dev pytest tests/test_tools/test_search.py -v`
  - Evidence: PASSED 3/3 tests in tests/test_tools/test_search.py; verified AC-004, AC-005

### Phase 4: Turn-Level Schema Diffing

- [x] T-004 Schema Diffing Engine — Implement ToolDiffResult and ToolDiffer turn-level schema diffing
  Status: Done
  - Covers: `AC-006`, `AC-010`
  - Depends on: T-002
  - Proof: `uv run --extra dev pytest tests/test_tools/test_diffing.py -v`
  - Evidence: PASSED 4/4 tests in tests/test_tools/test_diffing.py; diff latency 0.04ms (<5.0ms SLA); verified AC-006, AC-010

### Phase 5: Modularity & System Integration

- [x] T-005 Package Integration — Re-export public symbols in tools package and verify AST single-class-per-file compliance
  Status: Done
  - Covers: `AC-009`
  - Depends on: T-003, T-004
  - Proof: `uv run --extra dev pytest tests/test_tools/test_architecture.py tests/ -v`
  - Evidence: PASSED 3/3 tests in tests/test_tools/test_architecture.py; verified AC-009 AST compliance and package re-exports

## Resume Notes

- All 5 tasks completed successfully with passing test evidence.

