# Standard Base Agent Harness — System Design

**Document:** System Design Document (SDD)  
**Version:** 1.0.0  
**Target Product:** Standard Base Agent Harness (`agent-harness`)  
**Objective:** Define the behavioral dynamics, state machines, operational protocols, and error-handling workflows for a standard, model-agnostic agent harness.  
**Companion Documents:**
- `SYSTEM_ARCHITECTURE.md` (High-Level Topology, Boundaries, and Components)
- `UNIVERSAL_AGENT_HARNESS_PRD.md` (Product Requirements Document v1.2.0)
- `IMPLEMENTATION_PLAN.md` (Feature Implementation Plan: 0 to Release)
- `adr/index.md` (19 Architecture Decision Records)

---

## 1. System Design Overview

While the **System Architecture** establishes what the components are and where their boundaries lie, the **System Design** defines **how they behave over time**: how state transitions occur, how events flow through asynchronous coroutines, and how edge cases and failures are deterministically handled.

The harness operates as a **single-threaded, asynchronous coroutine loop** driven by Python's `asyncio`. It coordinates three concurrent flows:
1. **The Primary Turn Sequence**: The chronological progression from user input to LLM response, tool execution, and turn finalization.
2. **The Steering Channel**: An asynchronous queue allowing callers to inject mid-flight guidance while tools execute.
3. **The Cancellation Signal**: A thread-safe event that immediately halts network requests and terminates subprocess process groups.

---

## 2. The Master Agent State Machine

The agent lifecycle is governed by an explicit state machine:

```mermaid
stateDiagram-v2
    [*] --> Idle: Initialize Agent
    Idle --> PreparingContext: prompt(user_input) Received
    
    PreparingContext --> CallingModel: Context Compiled & Wire Format Prepared
    
    CallingModel --> CallingModel: Stream Tokens (yield token events)
    CallingModel --> ParsingResponse: Generation Settled
    CallingModel --> Aborted: abort() Signaled
    
    ParsingResponse --> Settled: Response is Plain Text (No Tool Calls)
    ParsingResponse --> PreflightCheck: Model Requested Tool Calls
    
    PreflightCheck --> AwaitingApproval: PermissionMode.DEFAULT & Mutating Tool
    AwaitingApproval --> ExecutingTools: Approval Granted by Caller
    AwaitingApproval --> ToolBlocked: Approval Denied by Caller
    
    PreflightCheck --> ExecutingTools: Allowed (Mode == AUTO or Read-Only Tool)
    PreflightCheck --> ToolBlocked: Denied (Mode == PLAN and Mutating Tool)
    
    ExecutingTools --> PostflightOffload: Tool Finished (Produce ToolResult)
    ExecutingTools --> Aborted: abort() Signaled (os.killpg dispatched)
    
    ToolBlocked --> PostflightOffload: Error Result Appended
    
    PostflightOffload --> CheckingSteering: Tool Result Appended to History
    
    CheckingSteering --> PreparingContext: Steering Guidance Dequeued OR Turns < max_turns
    CheckingSteering --> Settled: Turns >= max_turns
    
    Settled --> Idle: Emit agent_end(completed)
    Aborted --> Idle: Emit agent_end(cancelled)
```

### State Definitions & Invariants

| State | Invariant / Behavior | Exit Trigger |
| :--- | :--- | :--- |
| **`Idle`** | Agent is awaiting input; no background tasks or active subprocesses. | Call to `agent.prompt(user_input)`. |
| **`PreparingContext`** | Prunes history if necessary, offloads prior outputs, and formats messages for the target LLM provider. | Context array ready. |
| **`CallingModel`** | Model is streaming tokens. Yields `token` events in real time. Listens to `_abort_event`. | Model emits `message_end` or `abort()` triggered. |
| **`ParsingResponse`** | Evaluates model stop reason. If tool calls exist, extracts tool names and arguments through the `JSONRepairEngine`. | Evaluated as text-only vs tool call. |
| **`PreflightCheck`** | Queries `PermissionChecker` for path traversal, command blocklists, and mode rules. | Yields `ALLOWED`, `DENIED`, or `AWAITING_APPROVAL`. |
| **`AwaitingApproval`** | Mutating action in `DEFAULT` mode pauses on an `asyncio.Future`. Caller is notified via `tool_preflight`. | Caller calls `agent.resolve_approval()`. |
| **`ExecutingTools`** | Executes read-only tools concurrently (`asyncio.gather`) and mutating tools serially behind an execution barrier. | Tool results returned. |
| **`PostflightOffload`** | If tool output exceeds $10,000$ chars, spools full text to disk and injects a 1,500-char tail preview. | Result appended to `messages`. |
| **`CheckingSteering`** | Checks `_steering_queue`. If user guidance was injected while tools were running, appends it to history. | Continues to next turn or settles. |
| **`Settled`** | Run completed successfully. Emits `turn_end` and `agent_end(completed)`. | Returns control to caller. |
| **`Aborted`** | Immediate cancellation. Dispatches `SIGKILL` to subprocess groups. Emits `agent_end(cancelled)`. | Returns control to caller. |

---

## 3. Core Operational Protocols

### 3.1 The Coroutine Event Stream Protocol
Communication between the harness engine and callers (CLI terminal, web UI, FastAPI SSE endpoints) is mediated by an asynchronous generator:

```python
async for event in agent.prompt(user_input):
    match event.type:
        case "token":
            print(event.delta, end="", flush=True)
        case "tool_start":
            print(f"[Tool: {event.tool_name}]")
        case "tool_end":
            print(f"[Finished: {event.tool_name} ({event.duration_ms}ms)]")
        case "agent_end":
            print(f"[Done: {event.final_status}]")
```

**Key Guarantee**: Events are strictly ordered and immutable. The generator yields control to the caller's event loop at every token delta and tool boundary, guaranteeing real-time UI updates without blocking.

### 3.2 The Interactive Approval Protocol (`ApprovalBroker`)
In production environments, agents must not perform state-mutating operations (`write`, `edit`, `bash`) without human confirmation unless explicitly placed in `AUTO` mode.

```
Caller (CLI/UI)                Agent Loop                 ApprovalBroker
      │                            │                            │
      │  prompt("Delete file")     │                            │
      ├───────────────────────────►│                            │
      │                            │  Check permission: bash    │
      │                            │  Requires approval!        │
      │                            │                            │
      │                            │  request_approval(call_id) │
      │                            ├───────────────────────────►│ (Creates Future)
      │  event: tool_preflight     │                            │
      │  (requires_approval=True)  │  await future              │
      │◄───────────────────────────┤  (Loop paused safely)      │
      │                            │                            │
      │  resolve_approval(call_id, │                            │
      │                   approved)│                            │
      ├────────────────────────────────────────────────────────►│ (Resolves Future)
      │                            │                            │
      │                            │◄───────────────────────────┤
      │                            │  Approval confirmed!       │
      │                            │  Execute tool...           │
```

**Key Guarantee**: The agent loop pauses asynchronously using an `asyncio.Future`. It does not use blocking Python `input()` calls, ensuring web servers (FastAPI/Tornado) and WebSocket connections remain fully responsive.

### 3.3 The In-Flight Steering & Cancellation Protocol
Long-running tools (such as test suites, large file searches, or build scripts) can run for tens of seconds. The harness provides two non-blocking out-of-band controls:

1. **`agent.steer(guidance: str)`**:
   - Pushes guidance text into an internal `_steering_queue`.
   - The active tool continues execution undisturbed.
   - When the tool completes, the engine dequeues all accumulated steering messages and prepends them to the next turn's prompt payload.
2. **`agent.abort()`**:
   - Sets a thread-safe `_abort_event`.
   - The active LLM stream task is instantly cancelled.
   - The active subprocess sandbox dispatches `os.killpg(pgid, signal.SIGKILL)` to terminate the shell and any descendant child processes within $< 50\text{ms}$.

---

## 4. Sequence Diagrams

### 4.1 End-to-End Multi-Turn Turn Cycle

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Caller
    participant Agent as Agent Engine
    participant Ctx as Context Manager
    participant LLM as Model Provider
    participant Perm as Permission Gate
    participant Tool as Tool & Sandbox

    User->>Agent: prompt("Find errors in app.log and fix them")
    Agent-->>User: event: agent_start

    Note over Agent: Turn 1: Inspect app.log
    Agent-->>User: event: turn_start (turn=1)
    Agent->>Ctx: prepare_context(messages)
    Ctx-->>Agent: context_payload
    Agent->>LLM: stream(context_payload)
    LLM-->>Agent: ToolCall: grep("ERROR", "app.log")
    Agent-->>User: event: message_end
    
    Agent->>Perm: check("grep", {"pattern": "ERROR", "file_path": "app.log"})
    Perm-->>Agent: Allowed (Read-only)
    
    Agent-->>User: event: tool_start("grep")
    Agent->>Tool: execute_grep("ERROR", "app.log")
    Tool-->>Agent: "Line 42: KeyError: 'user_id'"
    Agent-->>User: event: tool_end("grep", duration=12ms)
    Agent->>Agent: Append ToolResult to history
    Agent-->>User: event: turn_end (turn=1)

    Note over Agent: Turn 2: Fix bug in app.py
    Agent-->>User: event: turn_start (turn=2)
    Agent->>LLM: stream(history with grep result)
    LLM-->>Agent: ToolCall: edit("app.py", old="user['user_id']", new="user.get('user_id')")
    Agent-->>User: event: message_end

    Agent->>Perm: check("edit", {"file_path": "app.py"})
    Perm-->>Agent: Allowed (Within workspace)
    Agent-->>User: event: tool_start("edit")
    Agent->>Tool: execute_edit(...)
    Tool-->>Agent: "Successfully replaced 1 occurrence in app.py"
    Agent-->>User: event: tool_end("edit", duration=5ms)
    Agent->>Agent: Append ToolResult to history
    Agent-->>User: event: turn_end (turn=2)

    Note over Agent: Turn 3: Final Answer
    Agent-->>User: event: turn_start (turn=3)
    Agent->>LLM: stream(history with edit result)
    LLM-->>User: token deltas: "I found the KeyError and updated app.py to safely retrieve user_id."
    LLM-->>Agent: StopReason: "stop" (No tools)
    Agent-->>User: event: message_end
    Agent-->>User: event: turn_end (turn=3)
    Agent-->>User: event: agent_end(completed)
```

---

## 5. Error Handling & Failure Mode Analysis

| Failure Scenario | Root Cause | Harness Architectural Mitigation |
| :--- | :--- | :--- |
| **Malformed JSON in Tool Call** | LLM emits unquoted keys, markdown backticks (````json ... ````), or trailing commas. | `JSONRepairEngine.repair()` runs as a pre-pass before Pydantic parsing, auto-stripping markdown fences, trailing commas, and repairing brackets. |
| **Runaway Process / Infinite Loop** | LLM executes `bash(command="while true; do echo 1; done")`. | `HostSubprocessSandbox` enforces a strict 30s timeout. Upon expiry, `os.killpg(pgid, signal.SIGKILL)` is dispatched to the process group, killing the command and returning a structured timeout error to the agent. |
| **Directory Traversal Attack** | LLM emits `read(file_path="../../../etc/passwd")`. | `PermissionChecker` canonicalizes the path with `os.path.realpath()`. If `not target.startswith(workspace_root)`, it immediately rejects the call with `PathEscapeError` without touching disk. |
| **Sensitive File Exfiltration** | LLM attempts to read `.env`, `.pem`, or SSH keys. | `PermissionChecker` checks the path against regex deny patterns (`**/.env*`, `**/id_rsa*`). Access is blocked with a security violation error. |
| **Context Window Flooding** | LLM runs `cat huge_file.csv` or `find /` producing 100,000 chars. | `ContextManager.offload_large_output()` intercepts outputs $> 10,000$ chars, spools the raw output to `/tmp/agent_outputs/output_<id>.txt`, and injects only a 1,500-char tail preview into the prompt. |
| **Network Disconnection to LLM** | Model API drops connection mid-stream. | The provider catches `APIConnectionError`, yields an explicit error `MessageEndEvent`, and the engine cleanly settles in `agent_end(error)` without leaving hanging subprocesses. |

---

*(End of Standard Base Agent Harness System Design)*
