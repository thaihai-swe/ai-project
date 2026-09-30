# Universal Base Agent Harness
# PRODUCT REQUIREMENTS DOCUMENT (PRD)

**Document Version:** 1.1.0
**Target Product:** Universal Base Agent Harness SDK (`agent-harness`)
**Status:** Approved for Implementation
**Standard:** Enterprise Autonomous Runtime & Tool Execution Specification

---

## 1. Executive Summary & Vision

The **Universal Base Agent Harness** is an enterprise-grade, model-agnostic runtime infrastructure designed to execute autonomous AI agents safely, deterministically, and with high throughput.

Foundational Large Language Models provide reasoning intelligence, but lack execution boundaries, hands, and isolation. The **Agent Harness** provides the complete operational environment:
* **The Stateful Loop**: Granular four-stage lifecycle hooks (`prepareRequest`, `beforeToolCall`, `afterToolCall`, `finishTurn`), steering queues, and mid-flight cancellation.
* **The Hands (Tools & Sandboxing)**: POSIX process group sandboxing, atomic file editing, ripgrep search, Git integration, and Model Context Protocol (MCP) clients.
* **The Shield (Governance & Permissions)**: Enforcing boundaries at the tool/sandbox layer (rather than relying on LLM self-policing), multi-level permission modes (`default`, `auto`, `plan`), path-level access rules, and command deny lists.
* **Context & Sub-Agent Management**: Offloading large tool outputs to disk to protect context windows, automatic semantic compaction, and spawning sub-agents with isolated context windows.
* **The Memory & Skills**: On-demand Markdown skill loader (`SKILL.md`), persistent cross-session memory, and hierarchical subagent spawning.
* **The Hands (Tools & Sandboxing)**: Subprocess Bash isolation, atomic file editing, ripgrep search, Git integration, and Model Context Protocol (MCP) clients.
By building this harness as an independent foundation, it serves as the unified runtime powering multiple downstream specialized applications:
1. **The Enterprise Coding Agent**: Autonomous software engineering, terminal execution, diff editing, and PR workflows (similar to Claude Code / OpenHarness).
2. **The Grounded RAG Platform ("Enterprise NotebookLM Pro")**: Zero-hallucination document intelligence, hybrid vector search, and NLI verification.
3. **Autonomous DevOps & SRE Agents**: Infrastructure diagnostics, log analysis, and incident triage.

---

## 2. Core Architectural Pillars

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                 UNIVERSAL AGENT HARNESS RUNTIME                                  │
├────────────────────────────────┬────────────────────────────────┬────────────────────────────────┤
│ 1. Zero Framework Bloat        │ 2. Tool-Level Sandbox Fencing  │ 3. Deterministic Observability │
│ • In-process Python 3.11+      │ • Trust the LLM, but fence the │ • 100% testable via mock       │
│ • Sub-millisecond loop latency │   tools at the OS layer        │   providers ($0 token cost)    │
│ • Full coroutine transparency  │ • Subprocess process groups    │ • Structured JSON event stream │
│ • Dual-message architecture    │ • Path canonicalization & rules│ • Full execution replayability │
└────────────────────────────────┴────────────────────────────────┴────────────────────────────────┘
```

---

## 3. The Core Subsystems

```
agent-harness/
├── engine/          # 1. Stateful Agent Loop & Branching Sessions (JSONL & SQLite WAL)
├── context/         # 2. Context Manager (Auto-Delta SHA-256, Must/Should Budget, Disk Offload)
├── tools/           # 3. Tool Engine (BaseTool, Two-Tier Loadout, Pydantic v2 schemas)
├── sandbox/         # 4. Pluggable Sandboxes (HostSubprocess os.setsid vs DockerContainer)
├── filesystem/      # 5. Atomic File Operations (Read, Write, Edit, Glob, Grep)
├── git/             # 6. Version Control Suite (Status, Diff, Commit, Branch)
├── permissions/     # 7. Governance Gate (Modes: default/auto/plan, path rules, commands)
├── hooks/           # 8. Four-Stage Lifecycle Interceptors (prepare, before, after, finish)
├── subagents/       # 9. Subagent Spawner (Isolated context windows, task delegation)
├── mcp/             # 10. Model Context Protocol Client (stdio & SSE transports)
├── skills/          # 11. Dynamic Skill Loader (On-demand SKILL.md parser & tool bundles)
├── providers/       # 12. Model Abstraction Layer (OpenAI, Anthropic, Ollama, Mock)
├── evals/           # 13. Paired Comparative Evals Harness (A/B cohort lift, rootless Docker)
├── compaction/      # 14. Tool Result Pruner & Historical Output Compaction
└── AGENTS.md        # Non-negotiable agent priority rules & verification contract
```

### 3.1 Subsystem 1: Stateful Agent Loop & Branching Sessions (`engine/`)
* **Dual-Message Architecture**: Distinguishes between internal rich `AgentMessage` representations (which can hold UI metadata, notifications, and tool telemetry) and provider-specific wire transcripts (`user`, `assistant`, `tool_call`, `tool_result`).
* **Steering & Follow-Up Queues**:
  - `agent.steer(msg)`: Injected while tools are running to steer the agent on its nearest step boundary.
  - `agent.followUp(msg)`: Queued to execute after the current turn naturally completes.
* **Mid-Stream Cancellation (`agent.abort()`)**: Thread-safe abort signal immediately halting token generation and terminating background subprocesses via POSIX process groups.
* **Dual Session Storage Backends**:
  1. *Linear JSONL (`SessionStore`)*: Simple append-only streaming event log (`~/.agent-harness/sessions/<session_id>.jsonl`) for lightweight resumption.
  2. *SQLite Tree-Branching (`SqliteSessionBackend`)*: ACID-compliant SQLite storage with WAL mode (`PRAGMA journal_mode=WAL`), supporting message DAG branching (`session.createBranch()`), point-in-time forking (`session.fork()`), and zero-lock snapshot isolation.
* **Deterministic JSON Healing Pre-Processor (`repair_json`)**: Pre-validates and heals malformed LLM tool arguments (stripping markdown ticks, removing trailing commas, and quoting naked keys) before Pydantic validation, eliminating preventable syntax errors.

### 3.2 Subsystem 2: Context Window Management & Auto-Delta Compilation (`context/`)
* **SHA-256 Session Auto-Delta Fingerprinting**: Tracks SHA-256 fingerprints of injected files and Markdown H2 sections in session state. In consecutive uncompacted turns, unchanged sources are omitted automatically, cutting context duplication by 40%–60%.
* **Must vs Should Budget Partitioning**: Categorizes prompt channels into non-negotiable `Must` sources (safety policies, tool definitions, immediate task instructions) and elastic `Should` sources (glossary, background docs, durable memories). When token limits approach, `Should` sources are gracefully dropped while `Must` sources are strictly preserved.
* **Tool Output Disk Offloading (DeepAgents Pattern)**: When a tool produces large outputs (e.g. `cat large_file.log` or huge `grep` output $> 10,000$ chars), the full output is spooled to a temporary disk path (`/tmp/agent_outputs/<id>.txt`), and an abbreviated tail snippet with the file path is injected into the LLM context.
* **Context Budgeting & Compaction**: Dynamically monitors active token usage (`tiktoken`). When history reaches 80% of model context window, triggers sliding-window summarization while strictly preserving the leading system prompt and recent turns.
* **`transformContext` Pipeline**: Extensible hook allowing callers to prune old messages, inject external RAG context, or enforce domain-specific formatting before conversion to LLM wire messages.

### 3.3 Subsystem 3: Tool Engine, Registry & Dynamic Lazy Loading (`tools/`)
* **Pydantic v2 Input Validation**: Every tool specifies strict, type-safe parameters using Pydantic models with automated JSON Schema export for LLM function calling.
* **Two-Tier Progressive Disclosure (Dynamic & Lazy Loading)**:
  - **Tier 1 (Always Active Primitives, ~1,500 tokens)**: `bash`, `read`, `write`, `edit`, `glob`, `grep`, plus two meta-tools: `skill(name)` and `tool_search(query)`.
  - **Tier 2 (Deferred / Lazy Suites, 0 tokens until mounted)**: Specialized tools (Git suite, external MCP tools, database query tools) are stored in an internal `ToolCatalog` and dynamically mounted on demand.
* **Two Activation Pathways**:
  1. *Skill-Coupled Tool Bundling*: When `skill(name)` executes, the harness reads the `tools: [...]` frontmatter list in `SKILL.md` and mounts those specific tools into the active schema for subsequent turns.
  2. *On-Demand Tool Discovery (`tool_search`)*: Calling `tool_search(query)` scans tool descriptions in the `ToolCatalog` and lazily mounts matching tools into the active loadout.
* **Turn-Level Schema Diffing & Eviction**:
  - The engine diffs active tools against the prior turn; if changed, it updates the provider tool declarations cleanly.
  - The `finish_turn` hook evicts Tier 2 tools when a specialized subtask concludes, resetting the footprint back to Tier 1.
* **Dual Execution Modes**:
  * `parallel`: Concurrently executes non-interfering tools (e.g. multiple `read` or `grep` operations) using `asyncio.gather`.
  * `sequential`: Enforces serial execution for state-mutating tools (`bash`, `write`, `edit`, `git_commit`).
* **Execution Barriers**: Guarantees that assistant message processing settles completely before tool preflight hooks execute.
* **Early Termination Signaling (`terminate: true`)**: Tools or hooks can return `terminate: true` to indicate that the automatic follow-up LLM call should be skipped and control returned to the caller.

### 3.4 Subsystem 4: Pluggable Sandbox Backends (`sandbox/`)
The harness abstracts shell execution behind a pluggable interface (`BaseSandboxBackend`), allowing 1-line toggling between local high-speed execution and zero-trust cloud isolation:
* **`HostSubprocessSandbox` (Local/Dev Default)**:
  - Spawns subprocesses on host using `preexec_fn=os.setsid` for POSIX process group isolation.
  - On cancellation or timeout, `os.killpg(SIGKILL)` is dispatched to the process group, eliminating runaway background processes.
  - Environment variables are scrubbed of sensitive secrets (`OPENAI_API_KEY`, `AWS_SECRET_ACCESS_KEY`).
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
  1. `default`: Prompts the user or upstream caller for interactive approval before executing any state-mutating operation (`bash`, `write`, `edit`). Read-only operations proceed automatically.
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

### 3.12 Subsystem 12: Model Abstraction Layer (`providers/`)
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

### 3.15 Subsystem 14: Paired Comparative Behavioral Evaluation Harness (`evals/`)
Built to prove agent capability lift and prevent regressions with statistical significance:
* **Paired Cohort A/B Runner**: Expands test cases into paired `(case, variant, model, run_number)` arms (e.g. `without_skills` vs `with_skills`). Alternates execution order to eliminate ordering and provider cache bias.
* **Rootless Containerized Isolation**: Every eval arm executes inside a fresh, unprivileged Docker container with dropped UID, pristine filesystem, and dedicated session storage.
* **Lift & Delta Math**: Automatically computes task pass-rate lift ($\Delta$), token consumption delta, and latency delta. If any arm experiences infrastructure failure, the pair is marked `BLOCKED` and headline metrics are withheld.
* **Deterministic Output Judges**: Verifies behavior against file tree state, git diffs, unit test exit codes, and JSON schemas rather than subjective LLM-as-a-judge scoring.

### 3.16 Subsystem 15: Structured Clarification, Deliverables & Tool Result Pruner (`compaction/`)
Modeled on DeepSeek Harness (`ask-user`, `present`, `pruner`):
* **`ask_user_question`**: Structured clarification gate asking precise questions with choice options (`options: [{label, description}]`), eliminating conversational filler.
* **`present`**: Explicit deliverable presentation gate where the agent declares output files (`files: [{path, description}]`), triggering UI highlights and diff previews.
* **Tool Result Pruning Compaction**: Replaces bulky tool results older than 4 turns with cryptographic one-line pointers, preserving the model's analytical deduction while reclaiming up to 70% of historical tokens.

---

## 4. End-to-End Event Stream Specification

The harness communicates with callers (CLI, Web UI, FastAPI SSE endpoints) via an immutable, typed event stream:

| Event Type | Timing | Payload Content |
| :--- | :--- | :--- |
| `agent_start` | Agent initializes run | `session_id`, `model`, `tools_declared` |
| `turn_start` | Beginning of conversational turn | `turn_index`, `timestamp` |
| `message_start` | Message begins emitting | `role` (`user`, `assistant`, `tool_result`) |
| `token` | Streaming token delta | `delta` (text chunk) |
| `message_end` | Message generation complete | `full_content`, `finish_reason` |
| `tool_preflight` | Permission check & preflight hook | `tool_call_id`, `tool_name`, `args`, `permission_mode` |
| `tool_start` | Tool begins execution | `tool_call_id`, `tool_name`, `timestamp` |
| `tool_update` | Long-running tool progress | `tool_call_id`, `partial_output` |
| `tool_end` | Tool execution complete | `tool_call_id`, `result`, `is_error`, `duration_ms` |
| `turn_end` | Turn concludes | `turn_index`, `token_usage`, `tool_call_count` |
| `agent_end` | Run settled or cancelled | `final_status` (`completed`, `cancelled`, `error`) |

---

## 5. Downstream Integration Strategy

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

---

## 6. Implementation Roadmap

### Phase 1: Engine Core, Context Management & Tool Registry (Days 1–3)
- [x] Comprehensive Architecture Documents & ADRs.
- [ ] Implement `BaseTool`, `ToolExecutionContext`, and `ToolResult`.
- [ ] Implement `ToolRegistry` with parallel vs sequential execution support.
- [ ] Implement Dual-Message pipeline: `AgentMessage`, `transformContext`, `convertToLlm`.
- [ ] Implement Context Window Manager & Disk Output Offloader.
- [ ] Implement `BaseLLMProvider` and `MockLLMProvider` for deterministic testing.
- [ ] Implement core `Agent` loop with streaming and `turn_start` / `turn_end` lifecycle.

### Phase 2: Filesystem, Sandboxed Bash & Git (Days 4–6)
- [ ] Implement `SubprocessSandbox` with execution timeouts, process groups, and output caps.
- [ ] Implement atomic `read`, `write`, `edit` (exact string match), `glob`, and `grep`.
- [ ] Implement Git suite (`git_status`, `git_diff`, `git_commit`, `git_branch`).
- [ ] Comprehensive unit test suite with 100% test coverage using `MockLLMProvider`.

### Phase 3: Governance, Sub-Agents, MCP & Skills (Days 7–9)
- [ ] Implement `PermissionChecker` with 3 modes (`default`, `auto`, `plan`) and path rules.
- [ ] Implement `LifecycleHooks` (`prepare_request`, `before_tool_call`, `after_tool_call`, `finish_turn`).
- [ ] Implement `SubagentSpawner` with isolated context windows.
- [ ] Implement `MCPClient` for external tool server integration.
- [ ] Implement on-demand `SkillLoader` parsing `SKILL.md` specifications.

### Phase 4: Packaging & Application Adapters (Days 10–12)
- [ ] Standalone package: `pip install agent-harness`.
- [ ] Build Coding Agent CLI adapter.
- [ ] Integrate harness directly into `RAG-production` backend as its agent execution core.

---
*(End of Universal Base Agent Harness PRD — v1.1.0)*
