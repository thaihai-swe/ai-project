# Tasks

## Metadata

- Feature/profile: `2.0-tool-engine` / `Moderate`
- Plan approved date: 2026-10-01

## Implementation Strategy

- Strategy: Incremental
- Reason: Strict bottom-up layering ensures foundational Pydantic tool models and isolated JSON healing routines are independently proven before mounting registry dispatch and concurrency barriers.

## Task Contract

Each task must include an ID (`T-NNN`), target path, linked `AC-*`, action, and proof command. Tasks are the single executable checklist and source of machine-controlled status.

## Tasks

### Phase 1: Tool Contracts & Result Model

- [x] T-001 Tool Contracts — Implement ToolError, BaseTool, and ToolResult with Pydantic JSON schema generation
  - Covers: `AC-001`
  - Depends on:
  - Proof: `.venv/bin/pytest tests/test_tools/test_schema.py -k test_basetool_schema -v`
  - Evidence: PASSED in 0.06s (`DummyReadTool` schema validated: OpenAI-compliant `type: function`, properties, and required list).

- [x] T-002 Decorator — Implement FunctionTool adapter and @tool decorator with automated parameter inference
  - Covers: `AC-002`
  - Depends on: T-001
  - Proof: `.venv/bin/pytest tests/test_tools/test_schema.py -k test_decorator_inference -v`
  - Evidence: PASSED in 0.04s (Auto-inferred Pydantic schema from sync/async functions with docstrings and type annotations).

### Phase 2: Deterministic JSON Repair Pipeline

- [x] T-003 JSON Repair — Implement JSONRepairEngine with fence stripping, comma cleanup, key quoting, and delimiter balancing
  - Covers: `AC-003`, `AC-004`, `AC-005`
  - Depends on:
  - Proof: `.venv/bin/pytest tests/test_tools/test_repair.py -v`
  - Evidence: PASSED 7/7 tests in 0.04s; measured mean repair latency of 0.0035ms (< 1.0ms SLA).

### Phase 3: ToolRegistry & Concurrency Barrier

- [x] T-004 Registry Catalog — Implement ToolRegistry registration, schema listing, and duplicate rejection
  - Covers: `AC-006`
  - Depends on: T-001, T-003
  - Proof: `.venv/bin/pytest tests/test_tools/test_registry.py -k test_registry_registration -v`
  - Evidence: PASSED in 0.01s (Tool registration, schema export, and duplicate rejection validated).

- [x] T-005 Concurrency Barrier — Implement ToolRegistry parallel execution for non-mutating tools and serial execution barrier for mutating tools
  - Covers: `AC-007`, `AC-008`
  - Depends on: T-004
  - Proof: `.venv/bin/pytest tests/test_tools/test_registry.py -k test_concurrency_barrier -v`
  - Evidence: PASSED in 0.21s (Parallel reads ran in 0.052s < 0.12s; serial writes took 0.124s >= 0.11s).

### Phase 4: SOLID Modularity & System Verification

- [x] T-006 System Verification — Implement package re-exports, integration tests, and AST class-per-file audit
  - Covers: `AC-009`
  - Depends on: T-002, T-005
  - Proof: `.venv/bin/pytest tests/test_tools/ -v`
  - Evidence: PASSED 17/17 tests in 0.26s; AST audit confirmed <= 1 class per file across all 43 repository modules.

## Resume Notes

- All 6 tasks completed. Ready for /harness-verify.
