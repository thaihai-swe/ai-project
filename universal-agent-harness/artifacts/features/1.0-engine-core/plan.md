# Implementation Plan: 1.0-engine-core

## Metadata
- Feature/profile: `1.0-engine-core` / `Moderate`
- Spec approved date: 2026-10-01
- Status: Ready
- Target Release: `v0.1.0` (Milestone 1)
- PRD Reference: `docs/UNIVERSAL_AGENT_HARNESS_PRD.md` Subsystems 1 & 12, §4, §5
- Implementation Plan Reference: `docs/IMPLEMENTATION_PLAN.md` Section 2

## Technical Context
- **Language/Version**: Python 3.11+ (Targeted on 3.14 runtime)
- **Primary Dependencies**: `pydantic>=2.0.0`, standard library `asyncio`, `typing`, `enum`, `pathlib`, `json`, `time`
- **Storage/Data**: Session JSON storage under `<session_dir>/<session_id>.json` using atomic temporary-file swap (`.tmp` $\rightarrow$ `.json`)
- **Target Platform**: POSIX systems (Linux x86_64/aarch64, macOS Darwin)
- **Performance Goals**:
  - Loop latency overhead $< 5.0\text{ ms}$ per turn (`AC-003`, `NFR-01`)
  - Abort settlement SLA $< 50\text{ ms}$ (`AC-007`, `NFR-02`)
  - $0 API token spend in CI/CD via `MockLLMProvider` (`AC-006`, `NFR-03`)
- **Key Constraints**:
  - **Strictly No High-Level Frameworks**: Direct prohibition of LangChain, AutoGen, CrewAI, LlamaIndex, Semantic Kernel (`NFR-05`). Pure standard library coroutines.
  - **SOLID Architecture**: Exactly one class per `.py` source file across all packages.

## Constraints
- **Non-goals**:
  - Subprocess OS-sandboxing (`HostSubprocessSandbox`) and process group management (Milestone v0.2.0).
  - Concrete filesystem tools (`read`, `write`, `edit`) and tool dynamic registry (Milestone v0.1.0 Feature Group 2).
  - SQLite WAL branching persistence (Milestone v0.4.0).
  - Live OpenAI / Anthropic cloud API connections (Milestone v0.4.0); this slice relies on the abstract provider seam and `MockLLMProvider`.
- **Security/trust boundaries**: Pure in-process coroutine orchestration. No shell subprocesses executed during this slice.
- **Preserved behavior**: Greenfield foundational component. Establishes the event stream, message DAG, and loop protocol for all subsequent subsystems.

## Approach: Technical Design & Architecture

### Deep Module Map & Responsibilities (Single Class Per File)

```
src/agent_harness/
├── __init__.py                     # Package root exports
├── constants.py                    # Class: EventType & SLA thresholds
│
├── exceptions/                     # Exceptions Subsystem (SOLID 1 class per file)
│   ├── __init__.py                 # Re-exports all exception classes
│   ├── base.py                     # Class: HarnessError
│   ├── abort.py                    # Class: LoopAbortedError
│   ├── turn_limit.py               # Class: TurnLimitReachedError
│   ├── provider.py                 # Class: ProviderError
│   └── session.py                  # Class: SessionPersistenceError
│
├── engine/
│   ├── __init__.py                 # Re-exports engine primitives
│   ├── loop.py                     # Class: Agent (Asynchronous while-loop orchestrator)
│   ├── session.py                  # Class: JsonSessionStore (Atomic JSON persistence)
│   │
│   ├── messages/                   # Dual-Message DAG Subsystem (1 class per file)
│   │   ├── __init__.py             # Re-exports message models
│   │   ├── role.py                 # Class: RoleEnum
│   │   ├── wire.py                 # Class: LLMWireMessage (Sanitized vendor projection)
│   │   └── agent_message.py        # Class: AgentMessage (Rich internal DAG node)
│   │
│   ├── events/                     # Typed Lifecycle Event Stream (1 class per file)
│   │   ├── __init__.py             # Discriminated union AgentEvent & re-exports
│   │   ├── base.py                 # Class: BaseAgentEvent
│   │   ├── agent_start.py          # Class: AgentStartEvent
│   │   ├── turn_start.py           # Class: TurnStartEvent
│   │   ├── message_start.py        # Class: MessageStartEvent
│   │   ├── token.py                # Class: TokenEvent
│   │   ├── message_end.py          # Class: MessageEndEvent
│   │   ├── tool_preflight.py       # Class: ToolPreflightEvent
│   │   ├── tool_start.py           # Class: ToolStartEvent
│   │   ├── tool_update.py          # Class: ToolUpdateEvent
│   │   ├── tool_end.py             # Class: ToolEndEvent
│   │   ├── turn_end.py             # Class: TurnEndEvent
│   │   └── agent_end.py            # Class: AgentEndEvent
│   │
│   └── steering/                   # Steering & Abort Subsystem (1 class per file)
│       ├── __init__.py             # Re-exports steering queue and signal
│       ├── queue.py                # Class: SteeringQueue (Thread-safe FIFO queue)
│       └── signal.py               # Class: AbortSignal (Thread-safe cancellation)
│
└── providers/                      # Provider Abstraction Seam (1 class per file)
    ├── __init__.py                 # Re-exports provider abstractions
    ├── chunk.py                    # Class: ProviderChunk
    ├── base.py                     # Class: BaseLLMProvider (Abstract protocol)
    └── mock.py                     # Class: MockLLMProvider (Deterministic test double)
```

### Module Specifications & Seams

#### 1. Messages Subsystem (`engine/messages/`)
- **Responsibility**: Maintain rich conversational history (`AgentMessage`) while projecting clean, vendor-sanitized payloads (`LLMWireMessage`) at invocation time.
- **Classes**:
  - `RoleEnum` (`role.py`): Enumeration of `system`, `user`, `assistant`, `tool_result`, `notification`.
  - `LLMWireMessage` (`wire.py`): Minimal wire representation (`role`, `content`, `tool_calls`, `tool_call_id`).
  - `AgentMessage` (`agent_message.py`): Rich domain model containing `id`, `role`, `content`, `tool_calls`, `tool_metadata`, `tags`, `timestamp`, and `.to_wire()` projection method.
- **Seam**: Tests observe `to_wire()` strips `tool_metadata`, `tags`, and internal IDs while preserving `role`, `content`, and `tool_calls`.

#### 2. Events Subsystem (`engine/events/`)
- **Responsibility**: Define the typed, immutable event stream for the entire harness using Pydantic v2 discriminated union.
- **Classes**: Each lifecycle event (`AgentStartEvent`, `TurnStartEvent`, `MessageStartEvent`, `TokenEvent`, `MessageEndEvent`, `ToolPreflightEvent`, `ToolStartEvent`, `ToolUpdateEvent`, `ToolEndEvent`, `TurnEndEvent`, `AgentEndEvent`) lives in its own `.py` module inheriting from `BaseAgentEvent`.
- **Seam**: `TypeAdapter(AgentEvent).validate_python(data)` automatically resolves to the concrete subclass based on the discriminator `type`.

#### 3. Providers Subsystem (`providers/`)
- **Responsibility**: Model provider abstraction seam allowing streaming token deltas and simulated tool call emissions.
- **Classes**:
  - `ProviderChunk` (`chunk.py`): Delta string, tool calls, finish reason, token usage.
  - `BaseLLMProvider` (`base.py`): Abstract protocol defining `stream_completion(...)`.
  - `MockLLMProvider` (`mock.py`): Scriptable test double with FIFO token streams, tool call simulation, and prompt inspection.

#### 4. Steering Subsystem (`engine/steering/`)
- **Responsibility**: Manage thread-safe in-flight steering guidance and mid-flight cancellation signals.
- **Classes**:
  - `SteeringQueue` (`queue.py`): Thread-safe FIFO queue (`put`, `drain`, `is_empty`).
  - `AbortSignal` (`signal.py`): Immediate out-of-band cancellation primitive (`abort`, `is_set`, `check_aborted`, `wait`).

#### 5. Session Storage Subsystem (`engine/session.py`)
- **Responsibility**: Atomically serialize and deserialize session conversation history as human-readable JSON files (`<session_id>.json`).
- **Class**:
  - `JsonSessionStore`: Manages atomic file persistence using `.tmp` swap and directory isolation.
- **Seam**: Tests verify roundtrip serialization: saving messages to a JSON file and reloading them restores exact IDs, roles, contents, and timestamps (`AC-009`).

#### 6. Core Asynchronous Loop (`engine/loop.py`)
- **Responsibility**: Orchestrate conversational turns via an asynchronous coroutine while-loop.
- **Class**:
  - `Agent`: Exposes `prompt(user_input)`, `steer(guidance)`, `abort()`, and manages session persistence.
- **Loop Sequence**:
  1. Yield `AgentStartEvent`.
  2. If session exists on disk, restore previous turns; append new user input and call `session_store.save()`.
  3. Enter while loop (`turn_index < max_turns` and not `abort_signal.is_set()`):
     - Yield `TurnStartEvent`.
     - Drain `_steering_queue` $\rightarrow$ if guidance present, append `AgentMessage(role=USER, content=guidance)`.
     - Compile wire messages: `[m.to_wire() for m in _history]`.
     - Yield `MessageStartEvent(role="assistant")`.
     - Stream chunks from `provider.stream_completion()`:
       - If `chunk.delta`: yield `TokenEvent(delta=chunk.delta)`.
       - Check `abort_signal`: if triggered, break immediately.
     - Finalize message: append `AgentMessage(role=ASSISTANT, content=accumulated_text)`.
     - Call `session_store.save()` to persist turn state.
     - Yield `MessageEndEvent` and `TurnEndEvent`.
     - If no tool calls requested, break loop.
  4. Yield `AgentEndEvent(final_status="completed" | "cancelled" | "turn_limit_reached")`.

## Design Trade-offs & Alternatives Considered (Design-it-Twice)

| Option | Depth / Seam / Blast Radius | Chosen? | Why Rejected or Kept |
| :--- | :--- | :---: | :--- |
| **A. Monolithic Message Model** | Single dictionary representing all message states. Shallow; zero translation. | No | Rejected: Pollutes internal history with vendor-specific schemas, leaks UI durations into API calls, and makes switching providers error-prone. |
| **B. Dual-Message DAG (`AgentMessage` + `LLMWireMessage`)** | Rich domain model with pure `.to_wire()` projection seam. Deep leverage. | **Yes** | Kept: Clean separation of domain audit history from external transport. Tests verify projection without touching network logic. |
| **C. Callback / Observer Pattern for Events** | `agent.on("token", callback)` registration. | No | Rejected: Difficult backpressure control, swallows exceptions inside callbacks, complicates async cancellation. |
| **D. Async Generator Event Stream** | `async for event in agent.prompt():` | **Yes** | Kept: Idiomatic Python 3.11+, natural backpressure, clean exception bubbling, and simple integration with FastAPI SSE endpoints or CLI loops. |
| **E. Monolithic File Layout** | Defining multiple classes per module (e.g. all events in `events.py`). | No | Rejected: Violates SOLID Single Responsibility Principle and creates high coupling across disparate event types. |
| **F. Single-Class-Per-File Package Architecture** | Each `.py` file encapsulates exactly one class with package `__init__.py` re-exports. | **Yes** | Kept: Maximum modularity, strict SOLID compliance, isolated unit testing, and zero namespace pollution. |

## Execution & Delivery Planning

### Ordered Milestone Roadmap
- **Milestone 1 (Scaffolding & Core Types)**:
  - Create package layout `src/agent_harness/`.
  - Implement `constants.py`, `exceptions/` package (1 class per file).
  - Implement `engine/messages/` package (`AgentMessage`, `LLMWireMessage`, `RoleEnum`).
  - Unit tests for message serialization and projection (`AC-004`).
- **Milestone 2 (Event Stream Protocol)**:
  - Implement `engine/events/` package (12 individual event files + `__init__.py`).
  - Unit tests for event validation and JSON serialization (`AC-001`, `AC-002`).
- **Milestone 3 (Mock Provider Fixture)**:
  - Implement `providers/base.py` (`BaseLLMProvider`) and `providers/chunk.py` (`ProviderChunk`).
  - Implement `providers/mock.py` (`MockLLMProvider` with FIFO queues and call recording).
  - Unit tests for mock streaming and tool call simulation (`AC-006`).
- **Milestone 4 (Steering & Abort Signals)**:
  - Implement `engine/steering/` package (`SteeringQueue`, `AbortSignal`).
  - Unit tests for non-blocking enqueue and concurrent abort triggers (`AC-005`, `AC-007`).
- **Milestone 5 (Session JSON Persistence)**:
  - Implement `engine/session.py` (`JsonSessionStore`).
  - Unit tests for atomic file saving, loading, and schema roundtripping (`AC-009`).
- **Milestone 6 (Agent Coroutine While-Loop & Session Integration)**:
  - Implement `engine/loop.py` (`Agent.prompt()`, `agent.steer()`, `agent.abort()`).
  - Integration tests for end-to-end event stream sequencing (`AC-001`).
  - Session resumption tests asserting past turns restored from `<session_id>.json` (`AC-009`).
  - Latency benchmark test asserting $< 5.0\text{ ms}$ overhead (`AC-003`, `NFR-01`).
  - Max turns safeguard test (`AC-008`).

### Rollback or Migration
- Isolated in-process package; no database migration or external service dependencies. Rollback is a simple code revert.

### Open Risks & Mitigations
- *Risk*: Async generator cancellation in Python can trigger `GeneratorExit` before yielding `AgentEndEvent`.
- *Mitigation*: Wrap prompt generator in a `try...finally` block that cleans up pending task references and guarantees emission of `AgentEndEvent(final_status="cancelled")`.
