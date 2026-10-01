# Feature Proposal: engine-core

## Metadata
- Feature slug: `engine-core`
- Profile: `Moderate`
- Date / owner: 2026-10-01 / Core Engineering
- Target Release: v0.1.0 (Milestone 1)

## Problem & Outcome
- **Problem statement**: Building autonomous agents with bloated third-party frameworks (LangChain, AutoGen, CrewAI, LlamaIndex, Semantic Kernel) introduces high-latency wrapper layers, obscure call stacks, broken streaming, and expensive token waste. The agent needs an in-process, pure Python 3.11+ coroutine loop with dual-message decoupling, typed event streaming, and bash-cost deterministic mock provider fixtures.
- **Desired observable outcome**: Developers can instantiate an `Agent` with `MockLLMProvider`, call `async for event in agent.prompt("test"): ...`, observe all 11 typed lifecycle events (`agent_start`, `turn_start`, `token`, `turn_end`, etc.), steer in-flight turns via `agent.steer()`, and abort generation cleanly via `agent.abort()`, with 100% test pass rate offline and sub-5ms internal loop latency.
- **Non-goals**: High-level orchestration frameworks are strictly prohibited. Subprocess OS-sandboxing, tool primitives, and SQLite branching persistence belong to subsequent feature slices.

## Proposed Approach
- **High-level architecture / public seams**:
  - `agent_harness.engine.messages`: `AgentMessage` (rich internal representation with tags, durations, metadata) and `LLMWireMessage` (strict wire schema formatted per provider).
  - `agent_harness.engine.events`: `AgentEvent` discriminated union defining the 11 PRD lifecycle event types.
  - `agent_harness.providers.base`: `BaseLLMProvider` abstract interface yielding async token/tool streams.
  - `agent_harness.providers.mock`: Scriptable `MockLLMProvider` supporting deterministic scripted responses and tool call simulations for offline TDD.
  - `agent_harness.engine.loop`: `Agent` class orchestrating the conversational while-loop (`agent.prompt`), in-flight steering queue (`agent.steer`), and thread-safe cancellation signal (`agent.abort`).
- **Alternatives rejected and why (Design-it-Twice comparison)**:
  - *Alternative A: Thread-based background workers*: Rejected due to high memory overhead, race conditions in event streaming, and GIL contention. Pure `asyncio` coroutine generators ensure sub-millisecond dispatch and thread-safe cancellation.
  - *Alternative B: Single monolithic message schema*: Rejected because directly exposing vendor wire types (e.g. OpenAI format) pollutes internal agent state with provider-specific quirks and leaks internal execution metadata to LLM APIs.
  - *Alternative C: Using LangChain / AutoGen / CrewAI*: Rejected because heavyweight wrappers violate the Zero Framework Bloat principle, obscure raw network traces, and break real-time streaming.
- **Preserved behavior**: Greenfield foundational component; adheres strictly to PRD §3.1, §4, §5, and §6 SLAs. Strictly zero high-level frameworks.

## Risks & Dependencies
- **Component dependencies**: Pure Python standard library `asyncio` and `pydantic>=2.0.0`. Zero external framework dependencies.
- **Security or migration risks**: Low; pure in-process data structures and coroutines. Cancellation signals must guarantee clean task cleanup without leaking unclosed generator handles.
- **Open questions**: None blocking.

## Disposition
- Approval decision: `Approved`
- Next skill/action: `/spec-plan`
