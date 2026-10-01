# Feature Specification: engine-core

## Metadata
- Feature: `engine-core`
- Profile: `Moderate`
- Status: `Approved`
- Owner: Core Engineering
- Target Release: `v0.1.0`
- Reference: `docs/IMPLEMENTATION_PLAN.md` Section 2 (Feature Group 1: Core Engine Loop & Stream)

## Problem Statement
Building autonomous agents using high-level frameworks (e.g. LangChain, AutoGen, CrewAI, LlamaIndex, Semantic Kernel) introduces substantial architectural liabilities:
1. **Framework bloat & overhead**: Multi-layer class abstractions add noticeable dispatch latency and make debugging low-level model streaming difficult.
2. **Coupled internal state**: Tying the agent's internal message representation directly to vendor wire formats pollutes the audit log with provider artifacts and leaks internal metadata into the LLM context.
3. **Lack of deterministic offline testing**: Without a scriptable mock provider that mirrors streaming responses and tool calls, test suites are forced to make live API calls (expensive, flaky, nondeterministic) or mock complex external library internals.
4. **Lack of in-flight steering & mid-stream control**: Users cannot redirect an agent mid-step or reliably abort a run without crashing the host process.

## Outcome
- **Observable result**: A lightweight, in-process, pure Python 3.11+ agent engine that runs an asynchronous conversational while-loop (`Agent.prompt`), yields typed events (`AgentEvent` discriminated union of 11 lifecycle types), cleanly translates between internal `AgentMessage` objects and vendor `LLMWireMessage` payloads, supports non-blocking mid-flight steering (`agent.steer`), provides instant cancellation (`agent.abort`), and is 100% testable offline at $0 cost via `MockLLMProvider`.
- **Minimum useful release**: Milestone v0.1.0 (`engine-core`) package with full unit test coverage and zero third-party framework dependencies beyond `pydantic>=2.0.0`.

## Scope
- **In scope**:
  - **FEAT-01**: In-process asynchronous agent coroutine while-loop (`Agent.prompt(user_input) -> AsyncGenerator[AgentEvent, None]`).
  - **FEAT-02**: Typed asynchronous event stream (`AgentEvent` discriminated union with all 11 PRD lifecycle event types).
  - **FEAT-03**: Dual-message DAG architecture (`AgentMessage` rich internal representation vs `LLMWireMessage` vendor projection).
  - **FEAT-04**: Non-blocking in-flight steering channel (`agent.steer(guidance)`).
  - **FEAT-05**: Out-of-band mid-flight cancellation (`agent.abort()`).
  - **FEAT-12**: Deterministic scriptable `MockLLMProvider` ($0-cost offline TDD test double).
  - **FEAT-44 (Slice 1 - Session JSON Storage)**: Session message history persistence to human-readable JSON files (`<session_id>.json`) for cross-run auditability and session resumption.
- **Out of scope / non-goals**:
  - High-level orchestration frameworks (LangChain, AutoGen, CrewAI, LlamaIndex, Semantic Kernel, DSPy) are strictly forbidden.
  - Subprocess OS-level process group execution (`HostSubprocessSandbox`) (Feature Group 3).
  - Concrete filesystem tools (`read`, `write`, `edit`, `glob`, `grep`) (Feature Group 4).
  - Tool dynamic registry & JSON repair engine (Feature Group 2).
  - SQLite WAL persistence and session DAG branching (Feature Group 10).
- **Preserved behavior**: Greenfield foundational component. Establishes the baseline contract for all downstream subsystems.

## Traceability Matrix: Implementation Plan Section 2 (v0.1.0)

| Feature ID | Feature Name | Implementation Plan Interface / Requirement | Spec Acceptance Criteria | Status |
| :--- | :--- | :--- | :--- | :--- |
| **FEAT-01** | In-Process Asynchronous Agent Loop | `agent.prompt(user_input: str) -> AsyncGenerator[AgentEvent, None]`; multi-turn while-loop; overhead $< 5.0\text{ ms}$ | `AC-001`, `AC-003`, `AC-008` | **100% Covered** |
| **FEAT-02** | Typed Asynchronous Event Stream | `AgentEvent` discriminated union emitting 11 lifecycle types (`agent_start`, `turn_start`, `message_start`, `token`, `message_end`, `tool_preflight`, `tool_start`, `tool_update`, `tool_end`, `turn_end`, `agent_end`) | `AC-001`, `AC-002` | **100% Covered** |
| **FEAT-03** | Dual-Message DAG Architecture | Decouple internal `AgentMessage` (rich metadata, durations, tags) from `LLMWireMessage` (clean vendor schema) | `AC-004` | **100% Covered** |
| **FEAT-04** | Non-Blocking In-Flight Steering | `agent.steer(guidance: str) -> None`; thread-safe queue; injected at immediate next turn boundary | `AC-005` | **100% Covered** |
| **FEAT-05** | Out-of-Band Mid-Flight Cancellation | `agent.abort() -> None`; thread-safe `asyncio.Event`; halts generation $< 50\text{ ms}$; emits `agent_end(final_status="cancelled")` | `AC-007` | **100% Covered** |
| **FEAT-12** | Deterministic Mock LLM Provider | `MockLLMProvider` FIFO token & tool streams; $0 API token cost; 100% offline TDD | `AC-006` | **100% Covered** |
| **FEAT-44 (Slice 1)** | Session Message History JSON Storage | Persist and resume complete `AgentMessage` history in `<session_id>.json` | `AC-009` | **100% Covered** |

## User Stories & Journeys (Moderate)

### User Story 1 - Deterministic Asynchronous Prompt Loop (Priority: P1) MVP
- **Description**: An application developer initializes an `Agent` with a `MockLLMProvider` and executes a prompt, consuming an asynchronous generator of typed `AgentEvent` items.
- **Why this priority**: Foundational core loop; without it, no agent interaction or tool dispatch can take place.
- **Independent Test**: `pytest tests/test_engine.py -k test_agent_prompt_loop`
- **Linked ACs**: `AC-001`, `AC-002`, `AC-003`, `AC-006`

### User Story 2 - Dual-Message Representation & Wire Serialization (Priority: P1) MVP
- **Description**: The agent maintains internal conversation history as rich `AgentMessage` objects and converts them to clean, minimal `LLMWireMessage` lists before sending to LLM providers.
- **Why this priority**: Prevents internal execution metadata from leaking to LLM providers while keeping full auditability.
- **Independent Test**: `pytest tests/test_messages.py -k test_dual_message_serialization`
- **Linked ACs**: `AC-004`

### User Story 3 - In-Flight Steering Injection (Priority: P2)
- **Description**: A user sends steering guidance via `agent.steer("stop searching and summarize now")` while the agent is executing; the agent dequeues the guidance and injects it into the prompt payload at the next step boundary.
- **Why this priority**: Essential for non-blocking human guidance during autonomous workflows.
- **Independent Test**: `pytest tests/test_engine.py -k test_inflight_steering`
- **Linked ACs**: `AC-005`

### User Story 4 - Immediate Mid-Stream Abort (Priority: P2)
- **Description**: A caller invokes `agent.abort()`; the agent halts token generation immediately, yields an `agent_end` event with `final_status="cancelled"`, and exits the coroutine cleanly.
- **Why this priority**: Required for UI interrupt buttons, timeout management, and safety containment.
- **Independent Test**: `pytest tests/test_engine.py -k test_abort_cancellation`
- **Linked ACs**: `AC-007`

### User Story 5 - Session Message History JSON Persistence (Priority: P1) MVP
- **Description**: The agent writes its message history to a human-readable JSON file for the session (`<session_id>.json`). When re-initialized with the same session ID, the agent restores past turns seamlessly.
- **Why this priority**: Required for crash resilience, offline session replay, human inspection, and cross-turn persistence.
- **Independent Test**: `pytest tests/test_session.py -k test_session_json_storage`
- **Linked ACs**: `AC-009`

## Acceptance Criteria

- `AC-001`: **Agent Event Stream Integrity (FEAT-02)**
  - **Given** an `Agent` initialized with a configured `MockLLMProvider`,
  - **When** `agent.prompt("Hello world")` is invoked,
  - **Then** the returned async generator yields events strictly following the PRD §4 lifecycle sequence: `agent_start` $\rightarrow$ `turn_start` $\rightarrow$ `message_start` $\rightarrow$ `token`* $\rightarrow$ `message_end` $\rightarrow$ `turn_end` $\rightarrow$ `agent_end`.
  - **Verification**: `pytest tests/test_events.py -k test_event_stream_lifecycle`

- `AC-002`: **Typed Discriminated Union Validation (FEAT-02)**
  - **Given** any emitted `AgentEvent`,
  - **When** validated against the `AgentEvent` Pydantic model union,
  - **Then** `event.type` uniquely identifies the payload schema and accessing type-specific attributes (`token.delta`, `agent_start.session_id`, `turn_end.token_usage`) does not raise validation or attribute errors.
  - **Verification**: `pytest tests/test_events.py -k test_agent_event_schema_types`

- `AC-003`: **Sub-5ms Internal Loop Latency Overhead (FEAT-01)**
  - **Given** an `Agent` running against a zero-delay `MockLLMProvider`,
  - **When** executing 100 consecutive turns,
  - **Then** the internal processing time spent in Python coroutine loop mechanics (excluding mock sleep) is $< 5.0\text{ ms}$ per turn.
  - **Verification**: `pytest tests/test_performance.py -k test_loop_latency_sla`

- `AC-004`: **Dual-Message Decoupling (FEAT-03)**
  - **Given** an internal `AgentMessage` populated with `role="assistant"`, `content="Thinking..."`, `tool_call_metadata={"duration_ms": 120}`, and UI display tags,
  - **When** serialized via `AgentMessage.to_wire()`,
  - **Then** the resulting `LLMWireMessage` strictly conforms to provider wire specs (`role`, `content`, `tool_calls`) and completely strips internal tags and execution metadata.
  - **Verification**: `pytest tests/test_messages.py -k test_message_wire_projection`

- `AC-005`: **In-Flight Steering Queue (FEAT-04)**
  - **Given** an agent running a multi-step sequence,
  - **When** `agent.steer("Focus on unit tests first")` is called while the agent is executing,
  - **Then** the steering message is enqueued non-blockingly and automatically injected as a `user` role message at the start of the immediate next step boundary.
  - **Verification**: `pytest tests/test_engine.py -k test_steering_injection_at_boundary`

- `AC-006`: **Deterministic $0-Cost MockLLMProvider (FEAT-12)**
  - **Given** a `MockLLMProvider` configured with pre-scripted responses (`[MockResponse(text="chunk1", "chunk2"), MockResponse(tool_calls=[...])]`),
  - **When** consumed by `Agent.prompt()`,
  - **Then** it streams tokens deterministically, consumes exactly 0 external network requests, requires 0 API keys, and records all prompt inputs for test assertions.
  - **Verification**: `pytest tests/test_mock_provider.py -k test_mock_provider_scripted_flow`

- `AC-007`: **Mid-Stream Abort & Cancellation (FEAT-05)**
  - **Given** an active `agent.prompt()` stream,
  - **When** `agent.abort()` is called concurrently,
  - **Then** the token streaming loop terminates in $< 50\text{ ms}$, yields an `agent_end` event with `final_status="cancelled"`, and releases all generator resources without hanging.
  - **Verification**: `pytest tests/test_engine.py -k test_abort_immediate_settlement`

- `AC-008`: **Turn Limit & Safeguards (FEAT-01)**
  - **Given** an `Agent` configured with `max_turns=3`,
  - **When** an autonomous sequence would exceed 3 turns without reaching completion,
  - **Then** the loop halts cleanly, emits a warning event, and completes with `final_status="turn_limit_reached"`.
  - **Verification**: `pytest tests/test_engine.py -k test_max_turns_enforcement`

- `AC-009`: **Session Message History JSON Storage & Resume (FEAT-44 Slice 1)**
  - **Given** an `Agent` initialized with `session_id="sess_123"` and a configured `session_dir`,
  - **When** the agent executes prompt turns or receives steering inputs,
  - **Then** the complete `AgentMessage` history is persisted atomically into `<session_dir>/sess_123.json` containing message IDs, timestamps, roles, contents, and tool metadata.
  - **When** a new `Agent` instance is created with `session_id="sess_123"`,
  - **Then** it automatically loads the stored message history from disk, preserving full conversational context without data loss.
  - **Verification**: `pytest tests/test_session.py -k test_session_persistence_roundtrip`

## Non-Functional Requirements (NFRs)

| NFR ID | Requirement | Metric / SLA | Linked ACs |
| :--- | :--- | :--- | :--- |
| **NFR-01** | Sub-5ms Loop Overhead | $\le 5.0\text{ ms}$ processing time per turn | `AC-003` |
| **NFR-02** | Rapid Cancellation Settlement | $\le 50\text{ ms}$ between abort signal and loop settlement | `AC-007` |
| **NFR-03** | Zero Token Test Spend | 100% test suite execution offline with 0 API tokens | `AC-006` |
| **NFR-04** | Pure Python Zero-Bloat | Python 3.11+ stdlib `asyncio` and `pydantic>=2.0.0` only | `AC-001`, `AC-002` |
| **NFR-05** | Zero High-Level Frameworks | Strictly no LangChain, AutoGen, CrewAI, LlamaIndex, Semantic Kernel | `AC-001`, `AC-003` |

## Constraints and Risk
- **Constraints**: Pure Python 3.11+ standard library asyncio. No external event brokers (Redis, RabbitMQ) or orchestration frameworks (LangChain, AutoGen, CrewAI).
- **Dependencies/touchpoints**: `pydantic>=2.0.0` for typed event schemas and wire model validation.
- **Risks and mitigations**:
  - *Risk*: Async generator cancellation in Python can trigger `GeneratorExit` or orphaned background tasks if not handled cleanly.
  - *Mitigation*: Wrap prompt generator in a `try...finally` block that cleans up pending task references and sets the abort event.

## Decisions
- **Locked decisions**:
  - Strictly zero high-level frameworks: LangChain, AutoGen, CrewAI, LlamaIndex, Semantic Kernel are prohibited.
  - Dual-Message architecture is mandatory: internal `AgentMessage` must never be conflated with vendor `LLMWireMessage`.
  - Event stream must use Pydantic v2 discriminated union with `type` as the discriminator field.
  - In-flight steering must be non-blocking and wait for step boundaries rather than forcibly mutating in-flight coroutine parameters.
- **Related ADRs**:
  - `ADR-0001`: In-Process Coroutine Loop Architecture Over LangChain/AutoGen
  - `ADR-0002`: Dual-Message Model Decoupling
  - `ADR-0003`: Discriminated Union Event Stream Protocol
  - `ADR-0004`: Non-Blocking In-Flight Steering via Step-Boundary Dequeue
  - `ADR-0005`: Asynchronous Cancellation Signal Contract
  - `ADR-0012`: Mock Provider Contract for Offline Deterministic TDD
