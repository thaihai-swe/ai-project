# Tasks

## Metadata

- Feature/profile: `1.0-engine-core` / `Moderate`
- Plan approved date: 2026-10-01

## Implementation Strategy

- Strategy: MVP-first
- Reason: Foundational core loop (`Agent.prompt`), typed event stream, mock provider, and session JSON storage establish the executable test surface required before subsequent subsystems can be mounted.

## Task Contract

Each task must include an ID (`T-NNN`), target path, linked `AC-*`, action, and proof command. Tasks are the single executable checklist and source of machine-controlled status.

## Tasks

### Phase 1: Setup & Foundational Data Models

- [x] T-001 Scaffolding — Implement package root, constants, and custom exceptions
  Status: Done
  - Covers: `AC-002`
  - Depends on:
  - Proof: `python3 -c "import agent_harness; from agent_harness.constants import EventType; print(EventType.TOKEN)"`
  - Evidence:
  Validation evidence: PYTHONPATH=src python3 -c import agent_harness... successfully imported and verified EventType.TOKEN


- [x] T-002 Messages — Implement AgentMessage, LLMWireMessage, and RoleEnum with .to_wire() projection
  Status: Done
  - Covers: `AC-004`
  - Depends on: T-001
  - Proof: `pytest tests/test_messages.py -v`
  - Evidence:

### Phase 2: Event Stream & Deterministic Mock Provider
  Validation evidence: .venv/bin/pytest tests/test_messages.py -v passed 5/5 tests in 0.12s confirming AgentMessage, LLMWireMessage, and .to_wire() projection (AC-004)


- [x] T-003 Events — Implement AgentEvent Pydantic v2 discriminated union with all 11 lifecycle event types
  Status: Done
  - Covers: `AC-001`, `AC-002`
  - Depends on: T-001
  - Proof: `pytest tests/test_events.py -v`
  - Evidence:
  Validation evidence: .venv/bin/pytest tests/test_events.py -v passed 4/4 tests validating all 11 lifecycle event types and discriminated union (AC-001, AC-002)


- [x] T-004 Mock Provider — Implement BaseLLMProvider protocol and scriptable MockLLMProvider test double
  Status: Done
  - Covers: `AC-006`
  - Depends on: T-002
  - Proof: `pytest tests/test_mock_provider.py -v`
  - Evidence:

### Phase 3: Steering, Cancellation & Session JSON Storage
  Validation evidence: .venv/bin/pytest tests/test_mock_provider.py -v passed 5/5 tests confirming BaseLLMProvider, ProviderChunk, and MockLLMProvider deterministic fixture (AC-006)


- [x] T-005 Steering & Abort — Implement SteeringQueue and AbortSignal with thread-safe cancellation
  Status: Done
  - Covers: `AC-005`, `AC-007`
  - Depends on: T-001
  - Proof: `pytest tests/test_steering.py -v`
  - Evidence:
  Validation evidence: .venv/bin/pytest tests/test_steering.py -v passed 3/3 tests confirming SteeringQueue and AbortSignal (< 50ms settlement) (AC-005, AC-007)


- [x] T-006 Session JSON Storage — Implement JsonSessionStore for atomic <session_id>.json persistence and resumption
  Status: Done
  - Covers: `AC-009`
  - Depends on: T-002
  - Proof: `pytest tests/test_session.py -v`
  - Evidence:

### Phase 4: Core Asynchronous Agent Loop & Verification
  Validation evidence: .venv/bin/pytest tests/test_session.py -v passed 4/4 tests verifying atomic JSON save, load, and schema roundtripping (AC-009)


- [x] T-007 Agent Loop — Implement Agent class and prompt() coroutine while-loop integrating events, steering, and session saving
  Status: Done
  - Covers: `AC-001`, `AC-005`, `AC-007`, `AC-008`, `AC-009`
  - Depends on: T-003, T-004, T-005, T-006
  - Proof: `pytest tests/test_engine.py -v`
  - Evidence:
  Validation evidence: .venv/bin/pytest tests/test_engine.py -v passed 5/5 tests validating Agent.prompt loop, event streaming, steering, cancellation, max turns, and session persistence (AC-001, AC-005, AC-007, AC-008, AC-009)


- [x] T-008 Performance & SLA Verification — Implement benchmark tests for sub-5ms latency and rapid abort settlement
  Status: Done
  - Covers: `AC-003`, `AC-007`, `NFR-01`, `NFR-02`, `NFR-03`, `NFR-04`, `NFR-05`
  - Depends on: T-007
  - Proof: `pytest tests/test_performance.py -v`
  - Evidence:

## Resume Notes

- Next recommended task: `T-001` (Package Scaffolding, Constants, and Exceptions)
  Validation evidence: .venv/bin/pytest tests/test_performance.py -v passed: mean turn latency 0.069ms <= 5.0ms SLA, abort settlement 0.005ms < 50ms SLA, zero high-level frameworks verified (AC-003, AC-007, NFR-01 to NFR-05)

