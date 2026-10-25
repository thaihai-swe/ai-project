# Universal Base Agent Harness
# PRODUCT REQUIREMENTS DOCUMENT (PRD)

**Document Version:** 1.2.0
**Target Product:** Universal Base Agent Harness SDK (`agent-harness`)
**Status:** Approved for Implementation
**Standard:** Enterprise Autonomous Runtime, Tool Execution & Governance Specification

---

## 1. Executive Summary & Product Vision

The **Universal Base Agent Harness** (`agent-harness`) is an enterprise-grade, model-agnostic runtime infrastructure designed to execute autonomous AI agents safely, deterministically, and with high throughput.

Foundational Large Language Models (LLMs) provide world-class reasoning capabilities, but they lack execution boundaries, hands, and isolation. In production, attempting to build autonomous agents on top of high-level frameworks (such as LangChain, AutoGen, CrewAI, LlamaIndex, Semantic Kernel, or DSPy) introduces critical architectural failure modes:
* **The Framework Bloat Tax**: Heavyweight wrappers obscure the raw network traces, introduce multi-millisecond coroutine delays, and make streaming, fine-grained cancellation, and token budgeting excessively difficult.
* **Leaky and Brittle Abstractions**: High-level frameworks continuously change internal abstraction layers, force artificial graph/chain paradigms onto standard while-loops, and wrap straightforward HTTP calls in bloated class hierarchies.
* **Security by Prompting**: Relying on LLM system prompts to prevent dangerous operations fails under prompt injection, tool confusion, or hallucinated bash commands.
* **The Static Tool Schema Tax**: Injecting 40+ tool definitions and massive skill instructions on every conversational turn wastes up to 14,000 input tokens per step, degrades tool-calling accuracy from 97% to 82%, and incurs hundreds of thousands of redundant tokens per session.

### Non-Negotiable Core Tenet: Strictly No High-Level Frameworks
The **Universal Base Agent Harness** strictly forbids the use of high-level agent frameworks or third-party orchestration libraries. All core mechanisms—including the conversational while-loop, state machine transitions, event streaming, tool dispatching, subprocess management, and message DAG transformations—**MUST be implemented exclusively in pure Python 3.11+ standard library (`asyncio`, `os`, `signal`, `sqlite3`, `pathlib`, `json`) and `pydantic>=2.0.0`** (for strict schema validation and serialization). No exceptions.

The **Agent Harness** replaces these brittle layers with an in-process, pure Python 3.11+ coroutine loop providing:
1. **The Stateful Loop**: Granular four-stage lifecycle hooks (`prepare_request`, `before_tool_call`, `after_tool_call`, `finish_turn`), steering queues, instant mid-flight cancellation, and dual persistence backends (streaming JSONL and SQLite WAL branching).
2. **The Hands (Tools & Sandboxing)**: POSIX process group sandboxing (`preexec_fn=os.setsid`), atomic file editing, ripgrep search, Git automation, and Model Context Protocol (MCP) interoperability.
3. **The Shield (Governance & Permissions)**: OS-level tool fencing, multi-level permission modes (`default`, `auto`, `plan`), realpath canonicalization preventing directory traversal, command blocklist filtering, and an asynchronous interactive Approval Broker.
4. **Context & Token Optimization**: Tool output disk offloading ($> 10,000$ chars), SHA-256 session auto-delta compilation, Must/Should budget partitioning, and Prompt-Cache Alignment (Static-Head / Dynamic-Tail).
5. **Dynamic Progressive Tool Disclosure**: Baseline footprint of only 8 Tier-1 primitive tools (~1,500 tokens), with on-demand mounting of specialized Tier-2 tools via `skill(name)` and `tool_search(query)`.
6. **DeepSeek Harness UX Primitives**: Deterministic human-in-the-loop clarification (`ask_user_question`), deliverable presentation (`present`), task planning (`todo_write`), and sliding-window tool result pruning (`ToolResultPruner`).
* **The Memory & Skills**: On-demand Markdown skill loader (`SKILL.md`), persistent cross-session memory, and hierarchical subagent spawning.

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                 UNIVERSAL BASE AGENT HARNESS                                     │
├────────────────────────────────┬────────────────────────────────┬────────────────────────────────┤
│ 1. Strictly No Frameworks      │ 2. Tool-Level Sandbox Fencing  │ 3. Deterministic Observability │
│ • Pure Python 3.11+ asyncio    │ • Trust the LLM, but fence the │ • 100% testable via mock       │
│ • No LangChain, AutoGen, CrewAI│   tools at the OS layer        │   providers ($0 token cost)    │
│ • Sub-millisecond loop latency │ • Subprocess process groups    │ • Structured JSON event stream │
│ • Dual-message DAG architecture│ • Path canonicalization & rules│ • Full execution replayability │
└────────────────────────────────┴────────────────────────────────┴────────────────────────────────┘
```

---

## 2. Target Downstream Applications

The harness is engineered as an unopinionated foundation powering three primary enterprise agent products:

```
                          ┌───────────────────────────────────┐
                          │   Universal Base Agent Harness    │
                          │        (agent-harness core)       │
                          └─────────────────┬─────────────────┘
                                            │
               ┌────────────────────────────┼────────────────────────────┐
               ▼                            ▼                            ▼
┌─────────────────────────────┐ ┌─────────────────────────────┐ ┌─────────────────────────────┐
│       Coding Agent          │ │   Enterprise RAG Platform   │ │      DevOps / SRE Agent     │
│ • Uses: bash, edit, git,    │ │ • Extends: BaseTool         │ │ • Uses: bash, ssh, cron,    │
│   glob, grep, lsp, skills   │ │ • Custom Tools: HybridSearch│ │   mcp, logs, metric fetch   │
│ • Interactive TUI / CLI     │ │   SelfRAGGrader, NLIVerify  │ │ • Alert triage automation   │
│ • Multi-file refactoring    │ │ • Web UI: 3-Column Canvas   │ │ • Incident post-mortems     │
└─────────────────────────────┘ └─────────────────────────────┘ └─────────────────────────────┘
```

1. **The Enterprise Coding Agent**: Autonomous software engineering, POSIX terminal execution, AST-aware diff editing, Git branching, and pull request generation (Claude Code / OpenHarness pattern).
2. **The Grounded Enterprise RAG Platform ("Enterprise NotebookLM Pro")**: Zero-hallucination document intelligence, hybrid dense/sparse vector search, self-RAG verification, and citational grounding.
3. **Autonomous DevOps & SRE Agents**: Infrastructure diagnostics, Kubernetes log triage, automated runbook execution, and incident remediation.

---

## 3. The 15 Core Subsystems Specification

The harness repository is strictly organized into 15 cohesive subsystems under `src/agent_harness/`:

```
agent-harness/
├── engine/          # 1. Stateful Loop & Branching Sessions (JSONL & SQLite WAL)
├── context/         # 2. Context Manager (Auto-Delta SHA-256, Must/Should Budget, Disk Offload)
├── tools/           # 3. Tool Engine (BaseTool, Two-Tier Loadout, Pydantic v2, JSON Repair)
├── sandbox/         # 4. Pluggable Sandboxes (Host Subprocess setsid vs Docker Container)
├── filesystem/      # 5. Atomic File Operations (Read, Write, Edit, Glob, Grep)
├── git/             # 6. Version Control Suite (Status, Diff, Commit, Branch)
├── permissions/     # 7. Governance Gate (Modes: default/auto/plan, path rules, approval broker)
├── hooks/           # 8. Four-Stage Lifecycle Interceptors (prepare, before, after, finish)
├── subagents/       # 9. Subagent Spawner (Isolated context windows, task delegation)
├── mcp/             # 10. Model Context Protocol Client (stdio & SSE transports)
├── skills/          # 11. Dynamic Skill Loader (On-demand SKILL.md parser & tool bundles)
├── providers/       # 12. Model Abstraction Layer (OpenAI, Anthropic, Ollama, Mock, Adapters)
├── evals/           # 13. Paired Comparative Evals Harness (A/B cohort lift, rootless Docker)
├── compaction/      # 14. Tool Result Pruner & Historical Output Compaction
└── ux/              # 15. DeepSeek Harness UX Primitives (ask_user_question, present, todo_write)
```

### 3.1 Subsystem 1: Stateful Agent Loop & Branching Sessions (`engine/`)
* **Dual-Message Architecture**:
  - `AgentMessage`: Rich internal representation storing roles (`system`, `user`, `assistant`, `tool_result`, `notification`), timestamps, tool execution metadata, UI display tags, and execution duration.
  - `LLMWireMessage`: Strict wire schema (`role`, `content`, `tool_calls`, `tool_call_id`) compiled dynamically by provider wire adapters.
* **In-Flight Steering Queue (`agent.steer(msg)`)**:
  - Non-blocking steering channel allowing users to inject mid-flight instructions while long-running bash or MCP tools execute.
  - Injected into the prompt payload on the immediate subsequent step boundary.
* **Mid-Stream Cancellation (`agent.abort()`)**:
  - Thread-safe `asyncio.Event` abort signal.
  - Immediately halts token generation, cancels in-flight network requests, and issues `SIGKILL` to subprocess process groups.
* **Dual Persistence Backends**:
  1. *Linear Streaming JSONL (`SessionStore`)*: Append-only JSONL event stream (`~/.agent-harness/sessions/<session_id>.jsonl`) for lightweight disaster recovery and streaming audits.
  2. *SQLite Tree-Branching (`SqliteSessionBackend`)*: ACID-compliant SQLite storage with WAL mode (`PRAGMA journal_mode=WAL`), supporting message DAG branching (`session.create_branch()`), point-in-time snapshot forking (`session.fork()`), and zero-lock snapshot isolation.
* **Deterministic JSON Healing Pre-pass (`JSONRepairEngine`)**:
  - Pre-validates and heals malformed LLM tool arguments (stripping markdown backticks, removing trailing commas, and auto-quoting naked JSON keys) before Pydantic schema validation.

### 3.2 Subsystem 2: Context Window Management & Auto-Delta Compilation (`context/`)
* **SHA-256 Session Auto-Delta Fingerprinting**:
  - Tracks SHA-256 cryptographic digests of injected files and Markdown H2 sections in session state.
  - In consecutive uncompacted turns, unchanged reference sources are omitted automatically, cutting context duplication by 40%–60%.
  - When `--full` is passed or compaction triggers, the fingerprint cache resets.
* **Must vs Should Budget Partitioning**:
  - `Must` Channels (Non-negotiable; always retained): Core safety rules (`AGENTS.md`), active tool JSON schemas, immediate user instructions, and recent turn results.
  - `Should` Channels (Elastic; trimmed on budget overrun): Background domain glossaries, durable memory heuristics, historical turns, and bounded search excerpts.
* **Tool Output Disk Offloading (DeepAgents Pattern)**:
  - When a tool produces output exceeding $10,000$ characters (configurable), the full raw output is spooled to disk (`/tmp/agent_outputs/<id>.txt`).
  - An abbreviated tail snippet ($<1,500$ chars) and explicit disk path pointer are injected into the LLM context.
* **Token Budgeting & Compaction**:
  - Dynamically monitors token usage (`tiktoken` / provider heuristic).
  - When history exceeds 80% of model context window, triggers sliding-window summarization while strictly preserving the leading system prompt and recent turns.

### 3.3 Subsystem 3: Dynamic & Lazy Tool Engine (`tools/`)
* **Pydantic v2 Contracts**: Every tool specifies strict, type-safe parameters using Pydantic models with automated JSON Schema export.
* **Two-Tier Progressive Disclosure**:
  - **Tier 1 (Core Primitives, ~1,500 tokens)**: `bash`, `read`, `write`, `edit`, `glob`, `grep`, plus two meta-tools: `skill(name)` and `tool_search(query)`.
  - **Tier 2 (Deferred / Lazy Suites, 0 tokens until mounted)**: Specialized tools (Git suite, external MCP tools, database query tools) are stored in an internal `ToolCatalog` and dynamically mounted on demand.
* **Two Activation Pathways**:
  1. *Skill-Coupled Tool Bundling*: When `skill(name)` executes, the harness reads the `tools: [...]` frontmatter list in `SKILL.md` and mounts those specific tools into the active schema for subsequent turns.
  2. *On-Demand Tool Discovery (`tool_search`)*: Calling `tool_search(query)` scans tool descriptions in the `ToolCatalog` and lazily mounts matching tools into the active loadout.
* **Turn-Level Schema Diffing & Eviction**:
  - The engine diffs active tools against the prior turn; if changed, it updates the provider tool declarations cleanly.
  - The `finish_turn` hook evicts Tier 2 tools when a specialized subtask concludes, resetting the footprint back to Tier 1.
* **Dual Execution Modes**:
  - `parallel`: Concurrently executes non-interfering tools (e.g. multiple `read` or `grep` operations) using `asyncio.gather`.
  - `sequential`: Enforces serial execution for state-mutating tools (`bash`, `write`, `edit`, `git_commit`).
* **Execution Barriers**: Guarantees that assistant message processing settles completely before tool preflight hooks execute.
* **Early Termination Signaling (`terminate: true`)**: Tools or hooks can return `terminate: true` to indicate that the automatic follow-up LLM call should be skipped and control returned to the caller.

### 3.4 Subsystem 4: Pluggable Sandbox Backends (`sandbox/`)
* **`HostSubprocessSandbox` (Local/Dev Default)**:
  - Spawns subprocesses on host using `preexec_fn=os.setsid` for POSIX process group isolation.
  - On cancellation or timeout, `os.killpg(SIGKILL)` is dispatched to the process group, terminating runaway background processes.
  - Environment variables are scrubbed of sensitive secrets (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `AWS_SECRET_ACCESS_KEY`).
  - Configurable timeouts (default 30,000ms) and output caps (30,000 characters) with full output spooling to disk.
* **`DockerContainerSandbox` (Zero-Trust Cloud Production)**:
  - Spawns ephemeral Docker containers with CPU (`--cpus=2.0`), RAM (`--memory=2g`), and PID (`--pids-limit=100`) hardware limits.
  - Drops Linux capabilities (`--cap-drop=ALL`) and isolates network interfaces for untrusted code execution.
  - Automatically destroys containers on session finalization.

### 3.5 Subsystem 5: High-Performance Filesystem Suite (`filesystem/`)
* **`read`**: Reads UTF-8 text with line numbering, offset, and limit support to browse large source files efficiently.
* **`write`**: Atomically creates or replaces files via temporary swap files (`.tmp`) to prevent corrupted partial writes.
* **`edit`**: Targeted replacement of exact unique string occurrences (`old_string` $\to$ `new_string`). Enforces uniqueness checks to prevent ambiguous code replacements.
* **`glob`**: Fast filesystem traversal matching glob patterns (e.g., `src/**/*.py`), respecting `.gitignore` rules.
* **`grep`**: High-speed regex content search powered by `ripgrep` binary (or optimized Python fallback), returning line numbers and surrounding context.

### 3.6 Subsystem 6: Git & Version Control Suite (`git/`)
* **`git_status`**: Returns clean working tree status, staged files, unstaged modifications, and untracked files.
* **`git_diff`**: Generates unified diffs for staged or unstaged changes with file path filtering.
* **`git_commit`**: Creates structured, conventional git commits with commit message validation.
* **`git_branch` / `git_checkout`**: Enables creating experimental feature branches and switching worktrees.

### 3.7 Subsystem 7: Security, Governance & Permission Gate (`permissions/`)
* **Tool-Level Fencing Principle**: Boundaries are enforced strictly at the OS and tool execution layer, not by hoping the LLM will follow system prompts.
* **3 Native Permission Modes**:
  1. `default`: Prompts the user or upstream caller for interactive approval via the asynchronous `ApprovalBroker` before executing any state-mutating operation (`bash`, `write`, `edit`, `git_commit`). Read-only operations proceed automatically.
  2. `auto`: Fully automated execution within sandboxed path boundaries. Ideal for CI/CD runners and trusted environments.
  3. `plan`: Strictly read-only mode. All write, edit, and bash execution requests are intercepted and blocked, allowing the agent to formulate plans and inspect code without modifying anything.
* **Path-Level Rule Engine**: Configurable regex patterns forbidding access to sensitive files:
  - Denied reads/writes: `**/.env*`, `**/id_rsa*`, `**/*.pem`, `/etc/**`, `/var/**`.
  - Path canonicalization via `os.path.realpath()` preventing symlink traversal attacks.
* **Command Blocklist Engine**: Blocks catastrophic bash invocations (`rm -rf /`, `mkfs`, `dd`, `DROP DATABASE`, `:(){ :|:& };:`).

### 3.8 Subsystem 8: Four-Stage Lifecycle Hooks (`hooks/`)
* **`prepare_request`**: Rebuilds canonical context immediately before every conversational provider request.
* **`before_tool_call`**: Preflight hook capable of inspecting, modifying, or blocking a tool call before execution begins.
* **`after_tool_call`**: Post-execution hook capable of sanitizing results, logging audit telemetry, or setting `terminate: true`.
* **`finish_turn`**: Finalizes a completed turn before `turn_end` is emitted; can return `{ action: "continue" }` (ensures another request) or `{ action: "end" }` (stops immediately).

### 3.9 Subsystem 9: Sub-Agent Spawning with Context Isolation (`subagents/`)
* **Context Isolation (DeepAgents / OpenHarness Pattern)**: Long-horizon or exploratory tasks (e.g. codebase research, log analysis) can be delegated to a child sub-agent with its own clean context window.
* **Task Boundary**: The parent agent passes a self-contained prompt to `subagent(prompt, tools)`. The sub-agent iterates internally through multiple turns and returns only its structured final report, preventing the parent context window from bloating with intermediate file inspections.

### 3.10 Subsystem 10: Model Context Protocol (MCP) Client (`mcp/`)
* **Universal Tool Interoperability**: Full compliance with the Anthropic Model Context Protocol specification.
* **Transports Supported**:
  - `stdio`: Spawns and manages local MCP server processes over standard input/output.
  - `sse`: Connects to remote MCP servers over HTTP Server-Sent Events.
* **Dynamic Resource & Tool Discovery**: Queries MCP servers at runtime (`tools/list`, `resources/list`) and dynamically mounts their capabilities into the agent's tool loadout.

### 3.11 Subsystem 11: Dynamic Skill Loader & Tool Bundler (`skills/`)
* **On-Demand Knowledge Injection**: Progressive disclosure: exposes lightweight skill names in the system prompt; loads the complete Markdown instructions into context only when the agent invokes `skill(name="...")`.
* **Skill-Coupled Tool Bundling**: `SKILL.md` frontmatter can declare associated tools (`tools: [git_status, git_diff, git_commit]`). When the skill is loaded, the harness automatically mounts these tools into the active tool schema.
* **Anthropic-Compatible `SKILL.md` Layout**: Discovers skills from `~/.agent-harness/skills/<name>/SKILL.md` and project root `.skills/<name>/SKILL.md`.

### 3.12 Subsystem 12: Model Abstraction & Wire Adapters (`providers/`)
* **Unified Interface**: `BaseLLMProvider` abstracting completions, streaming, and tool declarations.
* **Supported Backends**:
  - `OpenAIProvider`: GPT-4o, GPT-4o-mini, o1/o3-mini.
  - `AnthropicProvider`: Claude 3.5 Sonnet, Claude 3.5 Haiku (with native prompt caching and thinking tokens).
  - `OllamaProvider`: Local air-gapped models (Llama 3.1, DeepSeek-Coder, Qwen 2.5).
  - `MockLLMProvider`: Deterministic, offline provider simulating tool calls and streaming responses for $0-cost CI/CD testing.

### 3.13 Dynamic & Lazy Loading Efficiency Economics & SLAs

| Metric | Static Upfront Loading (40 tools) | Dynamic & Lazy Loading (Core + On-Demand) | Efficiency Gain |
| :--- | :---: | :---: | :---: |
| **System Prompt Tokens** | ~4,000 tokens | ~300 tokens (lightweight skill index) | **92.5% reduction** |
| **Tool Schemas Tokens** | ~10,000 tokens | ~1,200 tokens (6 core + 2 meta) | **88.0% reduction** |
| **Total Baseline Overhead / Turn** | **14,000 tokens** | **1,500 tokens** | **89.3% reduction** |
| **Session Token Waste (20 turns)** | 280,000 input tokens | ~30,000 input tokens | **250,000 tokens saved** |
| **Cost per 20-turn Session** | ~$0.84 | ~$0.09 | **~90% Cost Savings** |
| **Time-to-First-Token (TTFT)** | ~950ms | ~220ms | **~4× Faster Response** |
| **Tool Calling Accuracy** | 82% (tool confusion) | 97.5% (focused choice) | **+15.5% Precision** |

### 3.14 Subsystem 13: Prompt-Cache Alignment Architecture (Static-Head / Dynamic-Tail)
To maximize provider prompt caching discounts (Anthropic, DeepSeek, OpenAI) which provide up to a 90% discount on cached input tokens:
* **Static-Head (Immutable)**: Contains the base system guidelines and Tier-1 tool schemas. Never includes variable timestamps or ephemeral IDs.
* **Cache Breakpoint**: An explicit `cache_control: {"type": "ephemeral"}` metadata flag marks the boundary.
* **Dynamic-Tail (Mutable)**: Mounted Tier-2 tools, active skill documentation, and conversational history follow the breakpoint, guaranteeing that the Static-Head achieves a **100% cache hit rate** on every consecutive turn.

### 3.14 Subsystem 14: Paired Comparative Behavioral Evaluation Harness (`evals/`)
* **Paired Cohort A/B Runner**: Expands test cases into paired `(case, variant, model, run_number)` arms (e.g. `without_skills` vs `with_skills`). Alternates execution order to eliminate ordering and provider cache bias.
* **Rootless Containerized Isolation**: Every eval arm executes inside a fresh, unprivileged Docker container with dropped UID, pristine filesystem, and dedicated session storage.
* **Lift & Delta Math**: Automatically computes task pass-rate lift ($\Delta$), token consumption delta, and latency delta. If any arm experiences infrastructure failure, the pair is marked `BLOCKED` and headline metrics are withheld.
* **Deterministic Output Judges**: Verifies behavior against file tree state, git diffs, unit test exit codes, and JSON schemas rather than subjective LLM-as-a-judge scoring.

### 3.15 Subsystem 15: DeepSeek Harness UX Gates & Tool Result Pruner (`ux/`, `compaction/`)
* **`ask_user_question`**: Structured clarification gate asking precise questions with choice options (`options: [{label, description}]`), eliminating conversational filler.
* **`present`**: Explicit deliverable presentation gate where the agent declares output files (`files: [{path, description}]`), triggering UI highlights and diff previews.
* **`todo_write`**: Structured task list with replace-all semantics (`todos: [{content, status: "pending"|"in_progress"|"completed"}]`), ensuring visible multi-step tracking.
* **Tool Result Pruning Compaction (`ToolResultPruner`)**: Replaces bulky tool results older than 4 turns with cryptographic one-line pointers, preserving the model's analytical deduction while reclaiming up to 70% of historical tokens.

---

## Feature Completion Status (as of v0.1.0)

### Release Milestone v0.1.0: Core Loop & Tool Contracts — Completed

| Feature ID | Feature Name | Delivered In | Status |
| :--- | :--- | :--- | :--- |
| **FEAT-01** | In-Process Asynchronous Agent Loop (`agent.prompt`) | 1.0-engine-core | ✅ Done |
| **FEAT-02** | Typed Asynchronous Event Stream (`AgentEvent`) | 1.0-engine-core | ✅ Done |
| **FEAT-03** | Dual-Message DAG Architecture (`AgentMessage` vs `LLMWireMessage`) | 1.0-engine-core | ✅ Done |
| **FEAT-04** | Non-Blocking In-Flight Steering Channel (`agent.steer`) | 1.0-engine-core | ✅ Done |
| **FEAT-05** | Out-of-Band Mid-Flight Cancellation (`agent.abort`) | 1.0-engine-core | ✅ Done |
| **FEAT-06** | BaseTool Pydantic v2 Type Contract & JSON Schema Generator | 2.0-tool-engine | ✅ Done |
| **FEAT-07** | Deterministic JSON Repair Pre-pass (`JSONRepairEngine`) | 2.0-tool-engine | ✅ Done |
| **FEAT-11** | Parallel vs Sequential Execution Barrier (Slice 1: ToolRegistry) | 2.0-tool-engine | ✅ Done |
| **FEAT-12** | Deterministic Mock LLM Provider ($0-Cost TDD) | 1.0-engine-core | ✅ Done |

### Release Milestone v0.1.0: Core Loop & Tool Contracts — Deferred

| Feature ID | Feature Name | Reason for Deferral | Planned For |
| :--- | :--- | :--- | :--- |
| **FEAT-08** | Two-Tier Progressive Tool Disclosure (`DynamicToolRegistry`) | Requires skill bundling and tier-2 catalog infrastructure | Feature Group 2 Slice 2 |
| **FEAT-09** | Dynamic Tool Discovery Meta-Tool (`tool_search`) | Requires ToolCatalog fuzzy search and lazy mount plumbing | Feature Group 2 Slice 2 |
| **FEAT-10** | Turn-Level Schema Diffing & Tool Eviction | Requires finish_turn integration with registry reset | Feature Group 2 Slice 2 |

### Release Milestone v0.1.0: Metrics & SLAs — Verified

| Metric | Target | Achieved | Notes |
| :--- | :--- | :--- | :--- |
| **Loop Latency Overhead** | $< 5.0\text{ ms}$ per turn | 0.069 ms | *1.0-engine-core* |
| **JSON Repair Latency** | $< 1.0\text{ ms}$ per repair | 0.0035 ms | *2.0-tool-engine* |
| **Concurrency Parallelism** | $\approx \max(\text{duration}_i)$ | 3 reads in 0.052 s (< 0.12 s threshold) | *2.0-tool-engine* |
| **Concurrency Serialization** | $\ge \sum(\text{duration}_i)$ | 3 writes in 0.124 s (>= 0.11 s threshold) | *2.0-tool-engine* |
| **AST Single-Class-Per-File** | $\le 1$ class per `.py` file | 43/43 modules verified | Repo-wide audit |
| **Zero Framework Bloat** | No LangChain/AutoGen/CrewAI | ✅ Confirmed | NFR-05 |

---

## 4. End-to-End Event Stream Specification

The harness communicates with callers (CLI, Web UI, FastAPI SSE endpoints) via an immutable, typed event stream:

| Event Type | Timing | Payload Content | Purpose |
| :--- | :--- | :--- | :--- |
| `agent_start` | Agent initializes run | `session_id`, `model`, `tools_declared` | UI initializes session state |
| `turn_start` | Beginning of conversational turn | `turn_index`, `timestamp` | Increments step counter |
| `message_start` | Message begins emitting | `role` (`user`, `assistant`, `tool_result`) | Opens message bubble |
| `token` | Streaming token delta | `delta` (text chunk) | Real-time text streaming |
| `message_end` | Message generation complete | `full_content`, `finish_reason` | Finalizes message block |
| `tool_preflight` | Permission check & preflight hook | `tool_call_id`, `tool_name`, `args`, `requires_approval` | Prompts user if approval needed |
| `tool_start` | Tool begins execution | `tool_call_id`, `tool_name`, `timestamp` | Shows spinner / progress indicator |
| `tool_update` | Long-running tool progress | `tool_call_id`, `partial_output` | Streams bash stdout in real time |
| `tool_end` | Tool execution complete | `tool_call_id`, `result`, `is_error`, `duration_ms` | Displays tool exit code and preview |
| `turn_end` | Turn concludes | `turn_index`, `token_usage`, `tool_call_count` | Updates token usage widgets |
| `agent_end` | Run settled or cancelled | `final_status` (`completed`, `cancelled`, `error`) | Closes agent loop |

---

## 5. Non-Functional Requirements & Performance SLAs

1. **Loop Latency Overhead**: Internal harness orchestration overhead (excluding network calls to the LLM) must be $< 5.0\text{ ms}$ per turn.
2. **Memory Footprint**: Base SDK in-process footprint $< 100\text{ MB}$ RSS.
3. **Subprocess Termination SLA**: POSIX process group termination via `os.killpg(SIGKILL)` must execute within $< 50\text{ ms}$ upon timeout or abort.
4. **Token Savings SLA**: Two-tier dynamic loading must achieve $\ge 80\%$ token reduction on turn 1 compared to static 40-tool injection.
5. **Prompt Cache SLA**: The Static-Head layout must achieve $\ge 99\%$ cache hit rate across consecutive turns when utilizing Anthropic or DeepSeek prompt-caching providers.
6. **Zero-Token Testing SLA**: 100% of unit and integration test suites must run offline via `MockLLMProvider` without making external network calls.
7. **Strictly Zero High-Level Frameworks Invariant**: The harness core must remain completely free of external agent orchestration frameworks. Direct use or importation of LangChain, AutoGen, CrewAI, LlamaIndex, Semantic Kernel, DSPy, or equivalent wrappers is strictly prohibited. The runtime dependency tree consists strictly of Python 3.11+ standard library and `pydantic>=2.0.0` (with optional `httpx` for direct REST/SSE communication).

---

## 6. Approved vs. Forbidden Technologies

| Category | Approved Technologies | Strictly Forbidden Technologies |
| :--- | :--- | :--- |
| **Orchestration & State** | Pure Python 3.11+ `asyncio` coroutine while-loops, standard library primitives | LangChain, AutoGen, CrewAI, LlamaIndex, Semantic Kernel, DSPy |
| **Data Contracts & Typing**| `pydantic>=2.0.0`, standard library `dataclasses`, `typing` | Pydantic v1, marshmallow, untyped dictionaries |
| **Process Sandboxing** | POSIX `preexec_fn=os.setsid`, `os.killpg(SIGKILL)`, optional rootless Docker | Unfenced `subprocess.run()`, shell injection vulnerabilities |
| **Persistence** | Embedded `sqlite3` (WAL mode), append-only JSONL files | Heavy database servers (PostgreSQL, MySQL), vector database servers |
| **HTTP Transport** | Direct `httpx` async client for raw OpenAI/Anthropic/Ollama REST/SSE endpoints | Proprietary framework SDKs, monolithic middleware wrappers |

