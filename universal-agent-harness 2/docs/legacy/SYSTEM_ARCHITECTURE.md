# Standard Base Agent Harness — System Architecture

**Document:** System Architecture Document (SAD)  
**Version:** 1.0.0  
**Target Product:** Standard Base Agent Harness (`agent-harness`)  
**Objective:** Provide a clean, robust, and model-agnostic execution harness for learning and building autonomous AI agents from first principles.  
**Companion Documents:**
- `SYSTEM_DESIGN.md` (Behavioral Design, State Machines, and Protocols)
- `UNIVERSAL_AGENT_HARNESS_PRD.md` (Product Requirements Document v1.2.0)
- `IMPLEMENTATION_PLAN.md` (Feature Implementation Plan: 0 to Release)
- `adr/index.md` (19 Architecture Decision Records)

---

## 1. Executive Summary & Design Philosophy

Large Language Models (LLMs) provide reasoning capabilities, but they cannot directly read files, run terminal commands, or observe execution outcomes. To build an autonomous agent, an LLM must be paired with an **Agent Harness**—the software scaffolding that provides the conversational loop, the execution sandbox ("the hands"), the permission boundaries ("the shield"), and the event stream ("the watchtower").

Many developers attempt to build agents using heavyweight orchestration frameworks (such as LangChain, AutoGen, or CrewAI). However, these frameworks wrap basic operations in dozens of abstraction layers, making it difficult to debug prompt assembly, monitor token budgets, or understand the underlying coroutine lifecycle.

The **Standard Base Agent Harness** is designed from first principles with three core tenets:
1. **Zero Framework Bloat**: Pure Python 3.11+ standard library coroutines and Pydantic v2. No opaque wrappers; every component has an obvious, single responsibility.
2. **Tool-Level Fencing**: Security is enforced at the operating system and filesystem boundary (via path canonicalization and POSIX process groups), rather than relying on the LLM to follow prompt instructions.
3. **Deterministic & $0-Cost Testing**: Every loop transition, tool call, timeout, and steering mechanism is 100% testable offline using a deterministic `MockLLMProvider` without spending API tokens.

---

## 2. The 5 Core Architectural Pillars

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                STANDARD BASE AGENT HARNESS                                       │
├────────────────────────────────┬────────────────────────────────┬────────────────────────────────┤
│ 1. The Loop (Engine)           │ 2. The Brain (Providers)       │ 3. The Hands (Tools)           │
│ • Pure coroutine while-loop    │ • BaseLLMProvider interface    │ • Pydantic v2 type contracts   │
│ • Rich AgentMessage history    │ • OpenAI & Anthropic adapters  │ • 6 Core primitives (read,     │
│ • In-flight steering queue     │ • Scriptable MockLLMProvider   │   write, edit, glob, grep,     │
│ • Thread-safe abort signal     │   for $0-cost deterministic TDD│   bash) with atomic execution  │
├────────────────────────────────┴────────────────────────────────┴────────────────────────────────┤
│ 4. The Sandbox (Execution Safety)                               │ 5. The Shield (Governance)     │
│ • POSIX process groups (os.setsid) with os.killpg termination    │ • 3 Modes: default, auto, plan │
│ • Strict per-command execution timeout (kills runaway loops)    │ • Path realpath canonicalization│
│ • Host environment variable secret scrubbing                    │ • Command blocklist filtering  │
└──────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. High-Level Component Topology

```
                  ┌─────────────────────────────────────────┐
                  │       Caller (CLI / Terminal / UI)      │
                  └──────────────┬──────────────────────────┘
                                 │
                     AgentEvent  │  agent.prompt(user_input)
                     Stream (▲)  │  agent.steer(guidance)
                                 │  agent.abort()
                                 ▼
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                  AGENT HARNESS BOUNDARY                                          │
│                                                                                                  │
│   ┌──────────────────────────────────────────────────────────────────────────────────────────┐   │
│   │                               1. Stateful Agent Loop (Engine)                            │   │
│   │  • Message History Array [AgentMessage]        • In-Flight Steering Queue                │   │
│   │  • Active Turn Counter                         • Thread-Safe Abort Event                 │   │
│   └──────────────┬───────────────────────────────────────────┬───────────────────────────────┘   │
│                  │                                           │                                   │
│                  ▼                                           ▼                                   │
│   ┌───────────────────────────────┐           ┌──────────────────────────────────────────────┐   │
│   │    2. Context Management      │           │         3. Model Provider Layer              │   │
│   │  • Output Offloader (>10k ch) │           │  • BaseLLMProvider Contract                  │   │
│   │  • Sliding-Window Compactor   │           │  • OpenAI & Anthropic Wire Adapters          │   │
│   │  • Injected Reference Hashes  │           │  • Deterministic MockLLMProvider             │   │
│   └───────────────────────────────┘           └──────────────────────┬───────────────────────┘   │
│                                                                      │                           │
│                                                                      │ ToolCall (name, args)     │
│                                                                      ▼                           │
│   ┌───────────────────────────────┐           ┌──────────────────────────────────────────────┐   │
│   │     5. Permission Gate        │           │              4. Tool Engine                  │   │
│   │  • Modes: DEFAULT / AUTO /    │◄──────────┤  • BaseTool (Pydantic Schema Extraction)     │   │
│   │    PLAN (Read-Only)           │  Decision │  • ToolRegistry & Dispatch Barrier           │   │
│   │  • Path Canonicalization      │           │  • JSON Repair Pre-pass (Heals syntax bugs)  │   │
│   │  • Interactive ApprovalBroker │           └──────────────────────┬───────────────────────┘   │
│   └───────────────────────────────┘                                  │                           │
│                                                                      ▼                           │
│                                               ┌──────────────────────────────────────────────┐   │
│                                               │           6. Execution Sandbox               │   │
│                                               │  • HostSubprocessSandbox (os.setsid)         │   │
│                                               │  • Execution Timeout Watcher                 │   │
│                                               │  • Atomic Filesystem (read, write, edit)     │   │
│                                               └──────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 4. Subsystem Breakdown

### 4.1 Subsystem 1: The Engine & Loop (`agent_harness.engine`)
* **Role**: Central coordinator managing the turn lifecycle, message history, and user interactions.
* **Key Responsibilities**:
  * Alternates between dispatching messages to the model provider and executing tool requests.
  * Maintains an internal list of `AgentMessage` objects.
  * Exposes non-blocking steering (`agent.steer(guidance)`) and mid-flight cancellation (`agent.abort()`).
  * Emits an immutable stream of typed `AgentEvent` objects (`token`, `tool_start`, `tool_end`, `turn_end`, `agent_end`).

### 4.2 Subsystem 2: The Model Provider Layer (`agent_harness.providers`)
* **Role**: Abstracts communication with external LLM APIs and offline test fixtures.
* **Key Responsibilities**:
  * Unified streaming interface: `stream(messages, tools) -> AsyncGenerator[LLMChunk, None]`.
  * Wire protocol adapters: translates `AgentMessage` into provider-compliant JSON schemas (e.g. Anthropic's `tool_result` nested blocks vs. OpenAI's `role: "tool"`).
  * `MockLLMProvider`: scriptable fixture that yields pre-programmed text deltas and tool calls for 100% deterministic test coverage at $0 API cost.

### 4.3 Subsystem 3: Tool Engine & Contracts (`agent_harness.tools`)
* **Role**: Defines and registers the tools ("the hands") available to the agent.
* **Key Responsibilities**:
  * `BaseTool` abstract class using Pydantic v2 to automatically generate standard JSON Schemas.
  * `JSONRepairEngine`: pre-validates and heals malformed LLM tool arguments (stripping markdown fences, trailing commas, and unquoted keys) before schema validation.
  * Parallel vs. sequential execution scheduling: non-mutating tools (`read`, `grep`) execute concurrently, while mutating tools (`write`, `edit`, `bash`) execute serially behind a barrier.

### 4.4 Subsystem 4: Safe Execution Sandbox (`agent_harness.sandbox`)
* **Role**: Executes shell commands securely on the host operating system.
* **Key Responsibilities**:
  * Process Group Isolation: uses `preexec_fn=os.setsid` on POSIX systems to create a dedicated process group.
  * Timeout Enforcement: terminates runaway processes (e.g. `while true; do ... done`) via `os.killpg(pgid, signal.SIGKILL)` if execution exceeds the configured limit (default 30s).
  * Environment Sanitization: scrubs sensitive host environment variables (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `AWS_SECRET_ACCESS_KEY`) so untrusted commands cannot exfiltrate credentials.

### 4.5 Subsystem 5: Governance & Security Gate (`agent_harness.permissions`)
* **Role**: Prevents unauthorized modifications and destructive actions.
* **Key Responsibilities**:
  * Enforces 3 distinct permission modes:
    1. `AUTO`: Unrestricted automated execution within workspace bounds (ideal for CI/CD).
    2. `DEFAULT`: Mutating tools require interactive user approval via `ApprovalBroker`.
    3. `PLAN`: Read-only mode; mutating tools (`write`, `edit`, `bash`) are intercepted and blocked.
  * Path Canonicalization: resolves all file paths with `os.path.realpath()`, asserting that target files reside strictly inside the `workspace_root` (blocking `../../etc/shadow` directory traversal).
  * Command Blocklist: blocks catastrophic shell patterns (`rm -rf /`, `mkfs`, fork bombs).

### 4.6 Subsystem 6: Context Window Management (`agent_harness.context`)
* **Role**: Protects the LLM context window from being flooded by large tool outputs.
* **Key Responsibilities**:
  * Tool Output Disk Offloading: when a tool generates $> 10,000$ characters of output (e.g. a huge log dump), the full raw text is spooled to disk (`/tmp/agent_outputs/<id>.txt`), and an abbreviated tail snippet with the file path is injected into the prompt.
  * Sliding-Window Compaction: prunes historical turns when total token usage approaches the model's budget limit, always preserving the leading system prompt and the most recent turns.

---

## 5. Control & Data Flow Architecture

### 5.1 The Turn Execution Cycle
Every step in the agent's autonomous loop follows an invariant sequence:

```mermaid
sequenceDiagram
    autonumber
    actor Caller as Caller (UI / CLI)
    participant Loop as Agent Loop (Engine)
    participant Ctx as Context Manager
    participant LLM as Model Provider
    participant Perm as Permission Gate
    participant Tool as Tool & Sandbox

    Caller->>Loop: prompt(user_query)
    Loop-->>Caller: event: agent_start

    loop While turns < max_turns and not completed
        Loop-->>Caller: event: turn_start
        Loop->>Ctx: prepare_context(messages)
        Ctx-->>Loop: context_messages

        Loop->>LLM: stream(context_messages, tools)
        loop Token Streaming
            LLM-->>Loop: token delta
            Loop-->>Caller: event: token (delta)
        end
        LLM-->>Loop: ToolCall(id, name, args)
        Loop-->>Caller: event: message_end

        alt Has Tool Calls
            Loop->>Perm: check_permission(tool_name, args)
            alt Permission Granted
                Loop-->>Caller: event: tool_start(name)
                Loop->>Tool: execute(args)
                Tool-->>Loop: raw_output
                Loop->>Ctx: offload_if_large(raw_output)
                Ctx-->>Loop: safe_output
                Loop-->>Caller: event: tool_end(safe_output)
                Loop->>Loop: Append ToolResult to messages
            else Permission Denied
                Loop-->>Caller: event: tool_end(error)
                Loop->>Loop: Append ToolResult(error) to messages
            end
        else Plain Text Response (No Tools)
            Loop-->>Caller: event: turn_end
            break
        end
        Loop-->>Caller: event: turn_end
    end

    Loop-->>Caller: event: agent_end(completed)
```

---

## 6. Synthesis of Industry Proven Patterns

The architecture extracts the most successful, battle-tested patterns from top open-source projects:

| Proven Pattern | Source / Architectural Reference | How It Is Implemented in This Harness |
| :--- | :--- | :--- |
| **Agent-Computer Interface (ACI)** | `SWE-agent` (Princeton) | Instead of unbounded shell commands, the harness provides structured tools: `read` with line pagination, atomic `write`, and unique string `edit`. |
| **Typed Event Stream** | `OpenHands` | The loop yields fine-grained, immutable `AgentEvent` objects enabling real-time terminal UI updates and web streaming. |
| **Process Group Sandboxing** | `DeepSeek Harness` (`dsh`) | Subprocesses run in dedicated POSIX sessions (`os.setsid`) to ensure clean process termination (`os.killpg`) on timeout or user abort. |
| **Output Disk Offloading** | `DeepSeek Harness` (`dsh`) | Heavy tool outputs (>10k chars) are spooled to temporary files to keep the prompt clean and prevent context window exhaustion. |
| **Interactive Approval Gate** | `Claude Code` / POSIX Broker | `ApprovalBroker` uses asynchronous futures so human confirmation on mutating tools does not block the Python event loop. |

---

## 7. Architectural Non-Goals & Strict Invariants

To maintain zero bloat and absolute architectural clarity, the following are strictly **prohibited**:
* **Strictly No High-Level Frameworks**: The harness does NOT use, wrap, or depend on LangChain, AutoGen, CrewAI, LlamaIndex, Semantic Kernel, or DSPy. All coroutine loops, state transitions, and tool dispatching are implemented in pure standard library Python 3.11+ and Pydantic v2.
* **No multi-agent swarm networking**: This harness executes a single autonomous agent loop cleanly; subagents are spawned as isolated child runs.
* **No cloud VM orchestration**: Execution uses local host process groups and optional rootless Docker; no external proprietary sandboxing SaaS (like E2B or Modal).
* **No vector database dependencies**: Context is managed via direct windowing and disk offloading; no external vector database servers are required.

---

*(End of Standard Base Agent Harness System Architecture)*
