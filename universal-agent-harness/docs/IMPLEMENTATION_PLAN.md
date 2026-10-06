# Universal Base Agent Harness (`agent-harness`)
# FEATURE IMPLEMENTATION PLAN: 0 TO RELEASE (v1.0.0)

**Document Version:** 1.0.0  
**Target Product:** Universal Base Agent Harness SDK (`agent-harness`)  
**Scope:** Complete Functional Feature Backlog, Specifications & Acceptance Criteria  
**Release Target:** v1.0.0 Production Release  

---

## Table of Contents

- [1. Feature Release Roadmap (0 to v1.0.0)](#1-feature-release-roadmap-0-to-v100)
- [2. Feature Group 1: Core Engine Loop & Stream (v0.1.0)](#2-feature-group-1-core-engine-loop--stream-v010)
- [3. Feature Group 2: Dynamic Tool Engine & JSON Healing (v0.1.0)](#3-feature-group-2-dynamic-tool-engine--json-healing-v010)
- [4. Feature Group 3: Subprocess Sandboxing & Execution Safety (v0.2.0)](#4-feature-group-3-subprocess-sandboxing--execution-safety-v020)
- [5. Feature Group 4: Atomic Filesystem Suite (v0.2.0)](#5-feature-group-4-atomic-filesystem-suite-v020)
- [6. Feature Group 5: Security Gate, Path Rules & Approval Broker (v0.2.0)](#6-feature-group-5-security-gate-path-rules--approval-broker-v020)
- [7. Feature Group 6: Git Version Control Suite (v0.2.0)](#7-feature-group-6-git-version-control-suite-v020)
- [8. Feature Group 7: DeepSeek Harness UX Primitives (v0.3.0)](#8-feature-group-7-deepseek-harness-ux-primitives-v030)
- [9. Feature Group 8: Context Window & Token Optimization (v0.3.0)](#9-feature-group-8-context-window--token-optimization-v030)
- [10. Feature Group 9: Dynamic Skills & MCP Interoperability (v0.3.0)](#10-feature-group-9-dynamic-skills--mcp-interoperability-v030)
- [11. Feature Group 10: Lifecycle Hooks, Steering, Abort & Subagents (v0.3.0)](#11-feature-group-10-lifecycle-hooks-steering-abort--subagents-v030)
- [12. Feature Group 11: Production Model Providers & Wire Adapters (v0.4.0)](#12-feature-group-11-production-model-providers--wire-adapters-v040)
- [13. Feature Group 12: Session Persistence & SQLite WAL Branching (v0.4.0)](#13-feature-group-12-session-persistence--sqlite-wal-branching-v040)
- [14. Feature Group 13: Paired Comparative Behavioral Evaluations (v0.4.0)](#14-feature-group-13-paired-comparative-behavioral-evaluations-v040)
- [15. Feature Group 14: Interactive CLI REPL & Developer Experience (v1.0.0)](#15-feature-group-14-interactive-cli-repl--developer-experience-v100)
- [16. Complete Master Feature Checklist (0 to Release)](#16-complete-master-feature-checklist-0-to-release)
- [17. PRD Requirement-to-Feature Traceability Matrix](#17-prd-requirement-to-feature-traceability-matrix)

---

## 1. Feature Release Roadmap (0 to v1.0.0)

The implementation plan breaks down the 60 functional features across 5 progressive releases:

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                FEATURE PROGRESSION TO RELEASE                                    │
├────────────────────┬────────────────────┬────────────────────┬────────────────────┬──────────────┤
│ v0.1.0 Alpha Core  │ v0.2.0 Hands &     │ v0.3.0 Extensible  │ v0.4.0 Enterprise  │ v1.0.0 Prod  │
│                    │ Shield             │ & UX               │ Storage & Models   │ Release      │
├────────────────────┼────────────────────┼────────────────────┼────────────────────┼──────────────┤
│ • Pure Coroutine   │ • Process Sandbox  │ • DeepSeek UX Gates│ • Cloud Providers  │ • Terminal   │
│   Loop             │   (setsid)         │   (ask/present/todo│   (OpenAI/Anthropic│   CLI REPL   │
│ • Typed Events     │ • Atomic Filesystem│ • Large Output     │ • Prompt Caching   │ • E2E Test   │
│ • Dual-Message DAG │ • 3 Permission     │   Offloading (>10k)│ • SQLite WAL DAG   │   Matrix     │
│ • BaseTool Pydantic│   Modes            │ • Auto-Delta SHA   │   Branching        │ • Benchmarks │
│ • JSON Repair      │ • Async Approval   │ • SKILL.md Loader  │ • Paired Evals A/B │   & PyPI     │
│ • Two-Tier Tools   │   Broker           │ • MCP Client       │   Harness          │   Artifacts  │
│ • Mock LLM ($0 TDD)│ • Git Suite        │ • Subagents & Hooks│                    │              │
└────────────────────┴────────────────────┴────────────────────┴────────────────────┴──────────────┘
```

---

## 2. Feature Group 1: Core Engine Loop & Stream (v0.1.0)

### FEAT-01: In-Process Asynchronous Agent Loop
* **Requirement:** Execute autonomous multi-turn reasoning and tool invocation in pure Python 3.11+ coroutines without external framework wrappers.
* **Interface:** `agent.prompt(user_input: str) -> AsyncGenerator[AgentEvent, None]`
* **Behavior:**
  - Initializes session turn counter (`turn_index = 0`).
  - Appends user message to internal message history.
  - Alternates between calling LLM provider and dispatching requested tool calls until the model responds with plain text or max turns is reached.
* **Acceptance Criteria:**
  - Completes multi-turn task without blocking Python asyncio event loop.
  - Internal harness orchestration overhead $< 5.0\text{ ms}$ per turn.

### FEAT-02: Typed Asynchronous Event Stream
* **Requirement:** Expose a fine-grained, immutable event stream for real-time UI/CLI updates.
* **Interface:** `AgentEvent` discriminated union with event types:
  - `agent_start`: `session_id`, `model`, `tools_declared`
  - `turn_start`: `turn_index`, `timestamp`
  - `message_start`: `role`
  - `token`: `delta: str`
  - `message_end`: `full_content: str`, `finish_reason: str`
  - `tool_preflight`: `tool_call_id`, `tool_name`, `args`, `requires_approval: bool`
  - `tool_start`: `tool_call_id`, `tool_name`
  - `tool_update`: `tool_call_id`, `partial_output: str`
  - `tool_end`: `tool_call_id`, `result: str`, `is_error: bool`, `duration_ms: int`
  - `turn_end`: `turn_index`, `token_usage: dict`
  - `agent_end`: `final_status: "completed" | "cancelled" | "error"`
* **Acceptance Criteria:**
  - Events are emitted in chronological order.
  - Serialization to JSON matches the PRD §4 event specification.

### FEAT-03: Dual-Message DAG Architecture
* **Requirement:** Decouple internal rich session state from third-party vendor wire schemas.
* **Components:**
  - `AgentMessage`: Internal rich object storing roles (`system`, `user`, `assistant`, `tool_result`, `notification`), invocation metadata, tool duration, UI tags, and disk offload pointers.
  - `LLMWireMessage`: Sanitized wire schema (`role`, `content`, `tool_calls`, `tool_call_id`).
* **Acceptance Criteria:**
  - Internal history stores execution metadata without leaking vendor-specific payload fields.
  - Wire conversion drops internal UI tags while preserving message semantics.

### FEAT-04: Non-Blocking In-Flight Steering Channel
* **Requirement:** Allow users to inject guidance while tools or commands are running mid-turn.
* **Interface:** `agent.steer(guidance: str) -> None`
* **Behavior:**
  - Pushes text into a thread-safe `_steering_queue`.
  - Main loop dequeues all pending steering items at the immediate subsequent turn boundary and prepends them to the next prompt payload.
* **Acceptance Criteria:**
  - Calling `agent.steer()` does not interrupt active tool execution.
  - Dequeued guidance appears in the immediate subsequent turn's prompt.

### FEAT-05: Out-of-Band Mid-Flight Cancellation
* **Requirement:** Immediately halt generation and terminate running subprocesses on demand.
* **Interface:** `agent.abort() -> None`
* **Behavior:**
  - Sets thread-safe `asyncio.Event` abort flag.
  - Instantly cancels in-flight LLM HTTP streaming requests.
  - Emits `agent_end(final_status="cancelled")`.
* **Acceptance Criteria:**
  - Generation and background tasks halt within $< 50\text{ms}$.
  - System returns cleanly to `Idle` state without orphan tasks.

---

## 3. Feature Group 2: Dynamic Tool Engine & JSON Healing (v0.1.0)

### FEAT-06: BaseTool Pydantic v2 Type Contract & JSON Schema Generator
* **Requirement:** Automatic generation of OpenAI/Anthropic-compliant JSON Schema from typed tool parameters.
* **Interface:**
  ```python
  class BaseTool(ABC):
      name: str
      description: str
      is_mutating: bool = False
      parameters_schema: type[BaseModel]
      def get_schema(self) -> dict: ...
      async def execute(self, **kwargs) -> ToolResult: ...
  ```
* **Acceptance Criteria:**
  - Schema export generates compliant JSON Schema with `type: "object"`, `properties`, and `required` fields.
  - Parameter validation casts inputs and catches missing required fields.

### FEAT-07: Deterministic JSON Repair Pre-pass (`JSONRepairEngine`)
* **Requirement:** Heal common LLM syntax bugs before schema validation.
* **Interface:** `JSONRepairEngine.repair(raw_json_str: str) -> dict`
* **Capabilities:**
  1. Strips markdown backticks (````json ... ````).
  2. Removes trailing commas in objects and arrays (`{"a": 1,}` $\to$ `{"a": 1}`).
  3. Auto-quotes unquoted keys (`{name: "test"}` $\to$ `{"name": "test"}`).
  4. Auto-closes unclosed brackets/braces from truncated streams.
* **Acceptance Criteria:**
  - 100% of benchmark malformed JSON strings parse successfully without raising `json.JSONDecodeError`.

### FEAT-08: Two-Tier Progressive Tool Disclosure
* **Requirement:** Minimize baseline input tokens by loading only core primitives upfront.
* **Behavior:**
  - **Tier 1 (Core Baseline, ~1,500 tokens):** `bash`, `read`, `write`, `edit`, `glob`, `grep`, `skill`, `tool_search`.
  - **Tier 2 (Deferred Suites, 0 tokens until mounted):** Git tools, MCP tools, DB tools stored in `ToolCatalog`.
* **Acceptance Criteria:**
  - Initial turn declares only Tier-1 tools (~1,500 tokens).
  - Tier-2 tools are completely invisible to the LLM until mounted.

### FEAT-09: Dynamic Tool Discovery Meta-Tool (`tool_search`)
* **Requirement:** Allow LLM to discover and mount tools on demand.
* **Interface:** `tool_search(query: str, limit: int = 5) -> str`
* **Behavior:**
  - Searches `ToolCatalog` via fuzzy text / TF-IDF match against tool descriptions.
  - Automatically mounts matching tools into active `DynamicToolRegistry`.
* **Acceptance Criteria:**
  - LLM discovers deferred tools and immediately gains access to call them in subsequent turns.

### FEAT-10: Turn-Level Schema Diffing & Tool Eviction
* **Requirement:** Detect changes in active tool declarations and evict temporary tools.
* **Behavior:**
  - Compares active tool signatures between Turn $N$ and Turn $N-1$.
  - When a specialized subtask finishes, `finish_turn` hook resets active registry back to Tier 1.
* **Acceptance Criteria:**
  - Tool footprint reverts to Tier-1 baseline once specialized work completes.

### FEAT-11: Parallel vs Sequential Execution Barrier
* **Requirement:** Prevent race conditions on state-mutating actions while maximizing read concurrency.
* **Behavior:**
  - Non-mutating tools (`read`, `grep`, `glob`) execute concurrently via `asyncio.gather`.
  - Mutating tools (`bash`, `write`, `edit`, `git_commit`) execute serially behind an execution barrier.
* **Acceptance Criteria:**
  - Multiple file reads execute concurrently in a single turn.
  - Mutating operations never execute concurrently with other tools.

### FEAT-12: Deterministic Mock LLM Provider ($0-Cost TDD)
* **Requirement:** Enable 100% offline unit and integration testing without API keys or token spend.
* **Interface:**
  ```python
  mock = MockLLMProvider()
  mock.enqueue_token_stream(["Hello", " ", "World"])
  mock.enqueue_tool_call(name="read", arguments={"file_path": "test.txt"})
  mock.enqueue_assistant_reply("Done")
  ```
* **Acceptance Criteria:**
  - Simulates streaming token deltas, multi-tool turns, and network errors deterministically.
  - Zero external HTTP calls made during tests.

---

## 4. Feature Group 3: Subprocess Sandboxing & Execution Safety (v0.2.0)

### FEAT-13: POSIX Process Group Isolation (`HostSubprocessSandbox`)
* **Requirement:** Execute shell commands securely in dedicated process groups on POSIX systems.
* **Behavior:**
  - Spawns subprocess using `preexec_fn=os.setsid`.
  - Assigns dedicated process group ID (`pgid = os.getpgid(proc.pid)`).
* **Acceptance Criteria:**
  - Commands run in isolated sessions without detaching daemon background orphans.

### FEAT-14: Process Group Termination SLA Watcher
* **Requirement:** Terminate runaway processes and all child descendants on timeout or cancellation.
* **Behavior:**
  - Times out after configured limit (default: 30,000ms).
  - Dispatches `os.killpg(pgid, signal.SIGKILL)` to the entire process tree.
* **Acceptance Criteria:**
  - Infinite loops (`while true; do sleep 1; done`) killed in $< 50\text{ms}$ upon timeout.
  - Returns `ToolTimeoutError` with partial stdout captured up to the cutoff.

### FEAT-15: Host Environment Secret Scrubber
* **Requirement:** Prevent untrusted bash commands from exfiltrating credentials.
* **Behavior:**
  - Sanitizes `os.environ` before passing to subprocess.
  - Automatically scrubs: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `AWS_SECRET_ACCESS_KEY`, `GITHUB_TOKEN`, `DATABASE_URL`.
* **Acceptance Criteria:**
  - `echo $OPENAI_API_KEY` returns empty output in child shell.

### FEAT-16: Pluggable Docker Container Sandbox (`DockerContainerSandbox`)
* **Requirement:** Provide containerized isolation for zero-trust cloud deployments.
* **Behavior:**
  - Ephemeral Docker container with resource constraints: `--cpus=2.0`, `--memory=2g`, `--pids-limit=100`, `--cap-drop=ALL`.
  - Automatically cleans up container on session termination.
* **Acceptance Criteria:**
  - Commands execute inside isolated container filesystem with hardware caps.

---

## 5. Feature Group 4: Atomic Filesystem Suite (v0.2.0)

### FEAT-17: Paginated Line-Numbered File Reader (`read`)
* **Requirement:** Read UTF-8 text files efficiently without blowing token budgets.
* **Interface:** `read(file_path: str, offset: int = 1, limit: int = 2000) -> str`
* **Output Format:** Prefixes each line with line numbers (`1: content\n2: content`).
* **Acceptance Criteria:**
  - Respects offset and limit parameters.
  - Returns structured line-numbered text for easy LLM reference.

### FEAT-18: Atomic Swap File Writer (`write`)
* **Requirement:** Create or replace files atomically to avoid corrupting files on interrupted turns.
* **Interface:** `write(file_path: str, content: str) -> str`
* **Behavior:**
  - Writes to a temporary swap file `.tmp.<uuid>` in the target directory.
  - Flushes buffers to disk (`os.fsync`) and performs atomic `os.replace`.
* **Acceptance Criteria:**
  - Interrupted writes never leave partially written or zero-byte files on disk.

### FEAT-19: Unique-String Exact Match Code Editor (`edit`)
* **Requirement:** Perform deterministic, surgical code edits without rewriting entire files.
* **Interface:** `edit(file_path: str, old_string: str, new_string: str, replace_all: bool = False) -> str`
* **Safety Rule:**
  - Validates that `old_string` matches *exactly once* in the target file.
  - If matches $= 0$, raises `EditTargetNotFoundError`.
  - If matches $> 1$ and `replace_all=False`, raises `AmbiguousEditTargetError`.
* **Acceptance Criteria:**
  - Prevents ambiguous replacements. Successfully replaces target when unique.

### FEAT-20: Gitignore-Aware Fast Path Traversal (`glob`)
* **Requirement:** Discover files matching glob patterns while ignoring noise.
* **Interface:** `glob(pattern: str, path: str = ".") -> list[str]`
* **Behavior:**
  - Recursively matches file paths.
  - Automatically filters `.git/`, `node_modules/`, `__pycache__/`, `.venv/`.
* **Acceptance Criteria:**
  - Returns relative paths matching pattern, respecting VCS ignore directories.

### FEAT-21: High-Speed Regex Content Crawler (`grep`)
* **Requirement:** Search file contents quickly for patterns.
* **Interface:** `grep(pattern: str, path: str = ".", include: str = None) -> list[str]`
* **Behavior:**
  - Invokes `ripgrep` binary if installed; falls back to optimized Python crawler if missing.
  - Returns matching lines with file paths and line numbers.
* **Acceptance Criteria:**
  - Returns matches formatted as `path:line_number:content`.

---

## 6. Feature Group 5: Security Gate, Path Rules & Approval Broker (v0.2.0)

### FEAT-22: Three Multi-Level Permission Modes
* **Requirement:** Provide configurable operational governance modes.
* **Modes:**
  - `DEFAULT`: Read-only tools execute automatically; mutating tools (`bash`, `write`, `edit`, `git_commit`) pause for user confirmation.
  - `AUTO`: Unrestricted automated execution within workspace path boundaries (CI/CD mode).
  - `PLAN`: Strictly read-only mode; all mutating tools are intercepted and rejected.
* **Acceptance Criteria:**
  - In `PLAN` mode, attempting `write` or `bash` immediately fails with `PermissionDeniedError`.

### FEAT-23: Path Canonicalization & Workspace Boundary Validator
* **Requirement:** Block directory traversal attacks and symlink escapes.
* **Behavior:**
  - Canonicalizes all input paths using `os.path.realpath()`.
  - Verifies that target path starts with `workspace_root`.
* **Acceptance Criteria:**
  - Rejects `../../etc/passwd` with `PathEscapeError` before any filesystem access occurs.

### FEAT-24: Sensitive File Deny Engine
* **Requirement:** Prevent access to secret and credential files.
* **Patterns Blocked:** `**/.env*`, `**/id_rsa*`, `**/*.pem`, `/etc/**`, `/var/**`.
* **Acceptance Criteria:**
  - Reading or writing to `.env` or SSH keys is blocked across all permission modes.

### FEAT-25: Catastrophic Command Blocklist Engine
* **Requirement:** Block catastrophic terminal commands.
* **Patterns Blocked:** `rm -rf /`, `mkfs`, `dd`, `DROP DATABASE`, `:(){ :|:& };:`.
* **Acceptance Criteria:**
  - Subprocess sandbox rejects blocklisted command strings with `PermissionDeniedError`.

### FEAT-26: Asynchronous Interactive Human Approval Broker (`ApprovalBroker`)
* **Requirement:** Enable human confirmation on mutating actions without freezing the event loop.
* **Interface:**
  - `broker.request_approval(tool_call_id, details) -> asyncio.Future[ApprovalDecision]`
  - `agent.resolve_approval(tool_call_id: str, approved: bool, justification: str = "")`
* **Behavior:**
  - Pauses the turn coroutine on an unresolved `asyncio.Future`.
  - Emits `tool_preflight(requires_approval=True)`.
  - Resumes execution upon `resolve_approval()`.
* **Acceptance Criteria:**
  - Other asynchronous tasks continue running while awaiting approval.
  - Rejecting approval returns `ToolResult(is_error=True, output="Rejected by user")`.

---

## 7. Feature Group 6: Git Version Control Suite (v0.2.0)

### FEAT-27: Clean Working Tree Inspector (`git_status`)
* **Requirement:** Return clean git status breakdown for the repository.
* **Interface:** `git_status() -> dict`
* **Output:** Structured dictionary with `staged: list[str]`, `unstaged: list[str]`, `untracked: list[str]`, `branch: str`.
* **Acceptance Criteria:**
  - Accurately categorizes working tree files in a git repo.

### FEAT-28: Unified Diff Generator (`git_diff`)
* **Requirement:** Generate standard git diffs for staged or unstaged changes.
* **Interface:** `git_diff(file_path: str = None, staged: bool = False) -> str`
* **Acceptance Criteria:**
  - Produces valid unified diff output filterable by target file.

### FEAT-29: Structured Conventional Committer (`git_commit`)
* **Requirement:** Create conventional git commits with commit message validation.
* **Interface:** `git_commit(message: str, stage_all: bool = False) -> str`
* **Behavior:**
  - Marked `is_mutating = True`.
  - Runs `git commit -m "<message>"`.
* **Acceptance Criteria:**
  - Stages modified files if requested and records commit with message.

### FEAT-30: Feature Branch Manager (`git_branch`, `git_checkout`)
* **Requirement:** Enable agent to create and switch branches during exploratory tasks.
* **Interface:**
  - `git_branch(branch_name: str, create: bool = False) -> str`
  - `git_checkout(branch_name: str) -> str`
* **Acceptance Criteria:**
  - Successfully creates and checks out git branches.

---

## 8. Feature Group 7: DeepSeek Harness UX Primitives (v0.3.0)

### FEAT-31: Structured Clarification Gate (`ask_user_question`)
* **Requirement:** Resolve ambiguity through structured questions with choice options instead of vague conversational filler.
* **Interface:**
  ```python
  ask_user_question(
      questions=[
          {
              "id": "strategy",
              "header": "Database Strategy",
              "question": "Which schema approach should we use?",
              "options": [
                  {"label": "Postgres (Recommended)", "description": "Relational"},
                  {"label": "SQLite", "description": "Embedded"}
              ],
              "multi_select": False
          }
      ]
  )
  ```
* **Behavior:**
  - Pauses execution and yields `ask_user_question` event with question schema.
  - UI renders radio buttons / checkboxes and returns structured response.
* **Acceptance Criteria:**
  - User selection is returned to the agent mapped to question IDs.

### FEAT-32: Deliverable Presentation Gate (`present`)
* **Requirement:** Explicit deliverable declaration triggering UI highlights and diff previews.
* **Interface:** `present(files: list[dict[str, str]]) -> str`
  - Argument: `files=[{"path": "src/auth.py", "description": "JWT implementation"}]`
* **Behavior:**
  - Asserts that presented files exist on disk.
  - Emits deliverable event enabling UI file links and previews.
* **Acceptance Criteria:**
  - Fails if declared file does not exist. Emits valid presentation event on success.

### FEAT-33: Structured Task Planning Gate (`todo_write`)
* **Requirement:** Enforce multi-step task tracking with replace-all semantics.
* **Interface:** `todo_write(todos: list[dict[str, str]]) -> str`
  - Argument: `todos=[{"content": "Step 1", "status": "completed"}, {"content": "Step 2", "status": "in_progress"}]`
* **Safety Invariant:**
  - Complete list replacement on every call.
  - Enforces that at least one task is `in_progress` until all tasks are marked `completed`.
* **Acceptance Criteria:**
  - Replaces previous todo list cleanly. Validates status values (`pending`, `in_progress`, `completed`).

---

## 9. Feature Group 8: Context Window & Token Optimization (v0.3.0)

### FEAT-34: Tool Output Disk Offloading (`DiskOutputOffloader`)
* **Requirement:** Prevent large tool outputs from blowing the LLM context window.
* **Behavior:**
  - Intercepts tool outputs exceeding $10,000$ characters.
  - Spools full raw text to `/tmp/agent_outputs/output_<uuid>.txt`.
  - Replaces injected text with a $<1,500$-character tail preview and explicit file pointer.
* **Acceptance Criteria:**
  - Injected text size stays $< 1,600$ characters.
  - Full output is accessible on disk at the reported pointer path.

### FEAT-35: SHA-256 Session Auto-Delta Deduplication
* **Requirement:** Eliminate re-injecting unchanged reference documents across turns in the same session.
* **Behavior:**
  - Hashes injected files and Markdown H2 sections using SHA-256.
  - In subsequent uncompacted turns, unchanged sections are omitted from the prompt payload.
  - Passing `--full` or triggering compaction resets the cache.
* **Acceptance Criteria:**
  - Reduces redundant context duplication by 40%–60% across multi-turn sessions.

### FEAT-36: Must vs Should Token Budget Partitioning
* **Requirement:** Protect critical safety rules and active tool schemas from arbitrary truncation.
* **Hierarchy:**
  - `MUST` (Never truncated): Core safety policies (`AGENTS.md`), active tool schemas, current user instruction, most recent tool result.
  - `SHOULD` (Elastic): Background glossaries, search excerpts, older turns.
* **Behavior:**
  - If context exceeds 80% of window limit, trims `SHOULD` channels in reverse priority.
* **Acceptance Criteria:**
  - Core safety rules and active tool definitions are never truncated out of existence.

### FEAT-37: Historical Tool Result Pruner (`ToolResultPruner`)
* **Requirement:** Reclaim context space from older tool executions.
* **Behavior:**
  - For tool results older than $K=4$ turns, replaces verbose output bodies with a 1-line cryptographic pointer (`[Tool Result: bash exited 0; 4,210 bytes spooled to /tmp/...]`).
  - Preserves the model's reasoning and subsequent actions.
* **Acceptance Criteria:**
  - Reclaims up to 70% of historical tokens in long sessions while maintaining conversational coherence.

---

## 10. Feature Group 9: Dynamic Skills & MCP Interoperability (v0.3.0)

### FEAT-38: Anthropic-Compatible Skill Parser (`SkillParser`)
* **Requirement:** Parse dynamic skills defined in `SKILL.md` files.
* **Format:**
  ```markdown
  ---
  name: git-workflow
  description: Automate branching, committing, and pull requests
  tools: [git_status, git_diff, git_commit]
  ---
  # Git Workflow Instructions
  Guidelines for creating clean commits...
  ```
* **Acceptance Criteria:**
  - Validates YAML frontmatter and extracts associated tool lists and Markdown instructions.

### FEAT-39: Lightweight Skill Index Generator
* **Requirement:** Expose available skills to the LLM at near-zero token cost.
* **Behavior:**
  - Generates a compact index (e.g. `- git-workflow: Automate branching...`, ~300 tokens) injected into the system prompt.
* **Acceptance Criteria:**
  - Exposes 20+ skills using $< 400$ tokens in the baseline prompt.

### FEAT-40: On-Demand Skill Loader & Tool Bundler (`skill`)
* **Requirement:** Dynamically inject skill instructions and mount bundled tools when invoked.
* **Interface:** `skill(name: str) -> str`
* **Behavior:**
  - Injects full Markdown instructions into active context.
  - Automatically mounts all frontmatter-declared tools into `DynamicToolRegistry`.
* **Acceptance Criteria:**
  - Calling `skill("git-workflow")` mounts `git_status`, `git_diff`, `git_commit` for subsequent turns.

### FEAT-41: Model Context Protocol (MCP) Stdio Client
* **Requirement:** Connect to local MCP server processes over standard input/output.
* **Behavior:**
  - Spawns server process, handles JSON-RPC 2.0 handshake, queries `tools/list`.
  - Wraps remote tools in `BaseTool` instances mounted into `ToolCatalog`.
* **Acceptance Criteria:**
  - Successfully executes MCP tool over stdio transport and returns results to agent loop.

### FEAT-42: Model Context Protocol (MCP) SSE Client
* **Requirement:** Connect to remote MCP servers over HTTP Server-Sent Events.
* **Behavior:**
  - Connects to remote SSE stream, discovers tools, and handles remote invocations.
* **Acceptance Criteria:**
  - Successfully communicates with remote MCP HTTP server over SSE.

---

## 11. Feature Group 10: Lifecycle Hooks, Steering, Abort & Subagents (v0.3.0)

### FEAT-43: Four-Stage Granular Lifecycle Hooks (`AgentHooks`)
* **Requirement:** Provide extensible interceptors at every stage of the turn cycle.
* **Hooks:**
  1. `prepare_request(messages)`: Modify context before sending to provider.
  2. `before_tool_call(tool_name, args)`: Inspect, mutate, or reject tool call before execution.
  3. `after_tool_call(tool_name, result)`: Sanitize output or audit tool results.
  4. `finish_turn(turn_index, messages)`: Determine next action (`continue` vs `end`).
* **Acceptance Criteria:**
  - Hooks can intercept, modify arguments, or halt turns cleanly.

### FEAT-44: Early Turn Termination Controller (`terminate: true`)
* **Requirement:** Allow tools or hooks to signal immediate return of control to the caller.
* **Behavior:**
  - When a tool returns `terminate: true` (e.g. `ask_user_question`), the agent halts the automatic follow-up LLM step and settles the turn immediately.
* **Acceptance Criteria:**
  - Turn halts immediately without making an unnecessary follow-up LLM request.

### FEAT-45: Isolated Context Subagent Spawner (`SubagentCoordinator`)
* **Requirement:** Delegate complex subtasks to child agents without polluting parent context.
* **Interface:** `subagent(prompt: str, tools: list[str] = None) -> str`
* **Behavior:**
  - Spawns child `Agent` with an isolated context window and dedicated turn limit.
  - Subagent iterates independently and returns a synthesized summary to the parent.
* **Acceptance Criteria:**
  - Parent context window receives only the final summary; zero intermediate tool logs are leaked.

---

## 12. Feature Group 11: Production Model Providers & Wire Adapters (v0.4.0)

### FEAT-46: Unified Streaming Provider Contract (`BaseLLMProvider`)
* **Requirement:** Abstract LLM streaming and tool declaration under a vendor-agnostic interface.
* **Interface:** `stream(messages: list[AgentMessage], tools: list[BaseTool]) -> AsyncGenerator[LLMChunk, None]`
* **Acceptance Criteria:**
  - Supports streaming text tokens, tool call fragments, and stop reasons uniformly.

### FEAT-47: Decoupled OpenAI Wire Protocol Adapter
* **Requirement:** Map internal `AgentMessage` objects to OpenAI Chat Completions API format.
* **Behavior:**
  - Translates tool results into independent messages with `role: "tool"` and `tool_call_id`.
* **Acceptance Criteria:**
  - Emits valid OpenAI JSON schema without altering internal `AgentMessage` representations.

### FEAT-48: Decoupled Anthropic Wire Protocol Adapter & Prompt Caching
* **Requirement:** Map messages to Anthropic Messages API with Static-Head / Dynamic-Tail prompt caching.
* **Behavior:**
  - Maps tool results to `tool_result` blocks nested inside `user` role messages.
  - Inserts `cache_control: {"type": "ephemeral"}` at the breakpoint between Static-Head (system prompt & Tier-1 tools) and Dynamic-Tail (active tools, skills, history).
* **Acceptance Criteria:**
  - Static-Head breakpoint remains stable across turns, enabling up to 90% prompt caching discount.

### FEAT-49: OpenAI Provider (`OpenAIProvider`)
* **Requirement:** Native streaming integration with GPT-4o, GPT-4o-mini, and o1/o3-mini.
* **Acceptance Criteria:**
  - Streams tokens and parses function tool calls cleanly.

### FEAT-50: Anthropic Provider (`AnthropicProvider`)
* **Requirement:** Native streaming integration with Claude 3.5 Sonnet and Haiku with thinking tokens.
* **Acceptance Criteria:**
  - Streams text tokens, thinking tokens, and handles `tool_use` blocks.

### FEAT-51: Ollama Local Model Provider (`OllamaProvider`)
* **Requirement:** Support air-gapped local models (DeepSeek-Coder, Qwen 2.5, Llama 3.1).
* **Acceptance Criteria:**
  - Streams completions from local Ollama instance over HTTP.

---

## 13. Feature Group 12: Session Persistence & SQLite WAL Branching (v0.4.0)

### FEAT-52: Linear Streaming JSONL Session Audit Logger (`SessionStore`)
* **Requirement:** Lightweight, append-only persistence for disaster recovery and streaming audits.
* **Storage Location:** `~/.agent-harness/sessions/<session_id>.jsonl`
* **Acceptance Criteria:**
  - Appends events atomically. Recovers session state from JSONL on restart.

### FEAT-53: SQLite WAL Session Database (`SqliteSessionBackend`)
* **Requirement:** ACID-compliant relational persistence with WAL mode.
* **Schema:** `sessions`, `branches`, `turns`, `messages`, `snapshots`.
* **Configuration:** `PRAGMA journal_mode=WAL`, write timeouts, snapshot isolation.
* **Acceptance Criteria:**
  - Zero lock contention during concurrent reads and writes.

### FEAT-54: Session Message DAG Branching & Point-in-Time Forking
* **Requirement:** Fork experimental branches from any historical turn.
* **Interface:**
  - `create_branch(session_id: str, branch_name: str) -> str`
  - `fork(source_branch_id: str, fork_turn_index: int, new_branch_name: str) -> str`
* **Behavior:**
  - Copies DAG pointer references to Turn $N$; new turns append strictly to child branch.
* **Acceptance Criteria:**
  - Forking creates an independent branch without mutating or re-executing parent turns.

### FEAT-55: Zero-Replay Session Resumption (`Agent.resume_from_branch`)
* **Requirement:** Rehydrate complete agent state from database branch.
* **Interface:** `Agent.resume_from_branch(backend, branch_id) -> Agent`
* **Acceptance Criteria:**
  - Agent resumes execution immediately from the target branch state.

---

## 14. Feature Group 13: Paired Comparative Behavioral Evaluations (v0.4.0)

### FEAT-56: Paired Cohort A/B Runner with Alternating Arm Scheduler
* **Requirement:** Rigorously benchmark agent capability lift ($\Delta$) between configurations (e.g. without skills vs with skills).
* **Behavior:**
  - Expands test cases into paired arms: $(A, B)$ and $(B, A)$ execution order.
  - Alternates ordering to eliminate provider prompt cache and latency bias.
* **Acceptance Criteria:**
  - Runs paired arms in isolated sandboxes.

### FEAT-57: Deterministic Output Evaluator Judges
* **Requirement:** Evaluate task completion objectively without subjective LLM-as-a-judge scoring.
* **Judges:**
  - `ExitCodeJudge`: Checks script / test exit codes ($0$ vs non-zero).
  - `FileTreeDiffJudge`: Checks generated files against golden fixtures.
  - `JSONSchemaJudge`: Validates generated JSON outputs against target schema.
* **Acceptance Criteria:**
  - Deterministic evaluation yields 100% reproducible test scores.

### FEAT-58: Comparative Lift & Token Delta Statistics Engine
* **Requirement:** Calculate statistical lift in pass rate, latency, and token consumption.
* **Behavior:**
  - Computes $\Delta\text{PassRate} = \text{Pass}_B - \text{Pass}_A$.
  - Flags run `BLOCKED` if infrastructure failures occur.
* **Acceptance Criteria:**
  - Generates clear comparison summary table with delta metrics.

---

## 15. Feature Group 14: Interactive CLI REPL & Developer Experience (v1.0.0)

### FEAT-59: Interactive Terminal REPL Interface (`rich`-based CLI)
* **Requirement:** Provide a high-performance, beautiful terminal interface for human-in-the-loop interaction.
* **Features:**
  - Real-time syntax-highlighted streaming tokens.
  - Animated spinners during tool execution.
  - Interactive approval prompts for mutating tools (in `DEFAULT` mode).
  - Deliverable presentation diff preview.
  - Keyboard shortcuts for aborting (`Ctrl+C`) and steering.
* **Acceptance Criteria:**
  - Operates responsively in terminal without rendering glitches or race conditions.

### FEAT-60: End-to-End Test Suite, Benchmarks & Release Packaging
* **Requirement:** 100% test pass rate, verified performance SLAs, and distribution packaging.
* **Verification Targets:**
  - Internal loop latency $< 5.0\text{ ms}$.
  - Process group termination $< 50\text{ms}$.
  - Base SDK memory $< 100\text{ MB}$ RSS.
  - Dynamic tool loading token savings $\ge 80\%$.
* **Packaging:**
  - Standard `pyproject.toml` with `hatchling` / `flit` build backend.
  - Published wheel and source distribution.
* **Acceptance Criteria:**
  - Full test suite passes offline with 0 API tokens spent.

---

## 16. Complete Master Feature Checklist (0 to Release)

Use this checklist to track development progress from 0 to v1.0.0 release:

### Release Milestone v0.1.0: Core Loop & Tool Contracts
- [x] **FEAT-01**: In-Process Asynchronous Agent Loop (`agent.prompt`) — *Delivered in 1.0-engine-core*
- [x] **FEAT-02**: Typed Asynchronous Event Stream (`AgentEvent`) — *Delivered in 1.0-engine-core*
- [x] **FEAT-03**: Dual-Message DAG Architecture (`AgentMessage` vs `LLMWireMessage`) — *Delivered in 1.0-engine-core*
- [x] **FEAT-04**: Non-Blocking In-Flight Steering Channel (`agent.steer`) — *Delivered in 1.0-engine-core*
- [x] **FEAT-05**: Out-of-Band Mid-Flight Cancellation (`agent.abort`) — *Delivered in 1.0-engine-core*
- [x] **FEAT-06**: BaseTool Pydantic v2 Type Contract & JSON Schema Generator — *Delivered in 2.0-tool-engine*
- [x] **FEAT-07**: Deterministic JSON Repair Pre-pass (`JSONRepairEngine`) — *Delivered in 2.0-tool-engine*
- [x] **FEAT-08**: Two-Tier Progressive Tool Disclosure (`DynamicToolRegistry` / `ToolCatalog`) — *Delivered in 2.0-tool-engine-slice2*
- [x] **FEAT-09**: Dynamic Tool Discovery Meta-Tool (`tool_search`) — *Delivered in 2.0-tool-engine-slice2*
- [x] **FEAT-10**: Turn-Level Schema Diffing & Tool Eviction (`ToolDiffer` / `evict_tier2`) — *Delivered in 2.0-tool-engine-slice2*
- [x] **FEAT-11**: Parallel vs Sequential Execution Barrier — *Delivered in 2.0-tool-engine (Slice 1: ToolRegistry with concurrency barrier)*
- [x] **FEAT-12**: Deterministic Mock LLM Provider ($0-Cost TDD) — *Delivered in 1.0-engine-core*

### Release Milestone v0.2.0: Safe Hands, Shield & Git Suite
- [ ] **FEAT-13**: POSIX Process Group Isolation (`HostSubprocessSandbox`, `os.setsid`)
- [ ] **FEAT-14**: Process Group Termination SLA Watcher (`os.killpg`, $<50\text{ms}$)
- [ ] **FEAT-15**: Host Environment Secret Scrubber (`OPENAI_API_KEY`, etc.)
- [ ] **FEAT-16**: Pluggable Docker Container Sandbox (`DockerContainerSandbox`)
- [ ] **FEAT-17**: Paginated Line-Numbered File Reader (`read`)
- [ ] **FEAT-18**: Atomic Swap File Writer (`write`)
- [ ] **FEAT-19**: Unique-String Exact Match Code Editor (`edit`)
- [ ] **FEAT-20**: Gitignore-Aware Fast Path Traversal (`glob`)
- [ ] **FEAT-21**: High-Speed Regex Content Crawler (`grep`)
- [ ] **FEAT-22**: Three Multi-Level Permission Modes (`DEFAULT`, `AUTO`, `PLAN`)
- [ ] **FEAT-23**: Path Canonicalization & Workspace Boundary Validator (`os.path.realpath`)
- [ ] **FEAT-24**: Sensitive File Deny Engine (`.env*`, `id_rsa*`, `.pem`)
- [ ] **FEAT-25**: Catastrophic Command Blocklist Engine (`rm -rf /`, etc.)
- [ ] **FEAT-26**: Asynchronous Interactive Human Approval Broker (`ApprovalBroker`)
- [ ] **FEAT-27**: Clean Working Tree Inspector (`git_status`)
- [ ] **FEAT-28**: Unified Diff Generator (`git_diff`)
- [ ] **FEAT-29**: Structured Conventional Committer (`git_commit`)
- [ ] **FEAT-30**: Feature Branch Manager (`git_branch`, `git_checkout`)

### Release Milestone v0.3.0: UX Gates, Context Management & Extensibility
- [ ] **FEAT-31**: Structured Clarification Gate (`ask_user_question`)
- [ ] **FEAT-32**: Deliverable Presentation Gate (`present`)
- [ ] **FEAT-33**: Structured Task Planning Gate (`todo_write`)
- [ ] **FEAT-34**: Tool Output Disk Offloading (`DiskOutputOffloader`, $>10\text{k}$ chars)
- [ ] **FEAT-35**: SHA-256 Session Auto-Delta Deduplication
- [ ] **FEAT-36**: Must vs Should Token Budget Partitioning
- [ ] **FEAT-37**: Historical Tool Result Pruner (`ToolResultPruner`, $>4$ turns)
- [ ] **FEAT-38**: Anthropic-Compatible Skill Parser (`SkillParser`, `SKILL.md`)
- [ ] **FEAT-39**: Lightweight Skill Index Generator for System Prompt
- [ ] **FEAT-40**: On-Demand Skill Loader & Tool Bundler (`skill`)
- [ ] **FEAT-41**: Model Context Protocol (MCP) Stdio Client
- [ ] **FEAT-42**: Model Context Protocol (MCP) SSE Client
- [ ] **FEAT-43**: Four-Stage Granular Lifecycle Hooks (`AgentHooks`)
- [ ] **FEAT-44**: Early Turn Termination Controller (`terminate: true`)
- [ ] **FEAT-45**: Isolated Context Subagent Spawner (`SubagentCoordinator`)

### Release Milestone v0.4.0: Model Wire Adapters, SQLite WAL & Evals
- [ ] **FEAT-46**: Unified Streaming Provider Contract (`BaseLLMProvider`)
- [ ] **FEAT-47**: Decoupled OpenAI Wire Protocol Adapter
- [ ] **FEAT-48**: Decoupled Anthropic Wire Protocol Adapter & Prompt Caching
- [ ] **FEAT-49**: OpenAI Provider (`OpenAIProvider`)
- [ ] **FEAT-50**: Anthropic Provider (`AnthropicProvider`)
- [ ] **FEAT-51**: Ollama Local Model Provider (`OllamaProvider`)
- [ ] **FEAT-52**: Linear Streaming JSONL Session Audit Logger (`SessionStore`)
- [ ] **FEAT-53**: SQLite WAL Session Database (`SqliteSessionBackend`)
- [ ] **FEAT-54**: Session Message DAG Branching & Point-in-Time Forking
- [ ] **FEAT-55**: Zero-Replay Session Resumption (`Agent.resume_from_branch`)
- [ ] **FEAT-56**: Paired Cohort A/B Runner with Alternating Arm Scheduler
- [ ] **FEAT-57**: Deterministic Output Evaluator Judges (`ExitCode`, `FileTreeDiff`, etc.)
- [ ] **FEAT-58**: Comparative Lift & Token Delta Statistics Engine

### Release Milestone v1.0.0: Terminal DX, SLAs & Production Release
- [ ] **FEAT-59**: Interactive Terminal REPL Interface (`rich`-based CLI)
- [ ] **FEAT-60**: End-to-End Test Suite, Performance Benchmarks & Release Packaging

---

## 17. PRD Requirement-to-Feature Traceability Matrix

This matrix provides comprehensive, clause-by-clause verification that **100% of all requirements, interfaces, schemas, and non-functional SLAs** defined in `UNIVERSAL_AGENT_HARNESS_PRD.md` are covered in this implementation plan:

| PRD Section | PRD Requirement Description | Implementing Feature(s) | Verification & Acceptance Standard | Coverage Status |
| :--- | :--- | :--- | :--- | :---: |
| **PRD §1** | In-process Python 3.11+ coroutines, zero framework bloat, sub-ms latency overhead | **FEAT-01, FEAT-60** | Harness loop executes in pure asyncio; turn overhead $< 5.0\text{ ms}$. | 100% Covered |
| **PRD §1** | Tool-level sandbox fencing at OS layer (process groups, path rules) | **FEAT-13, FEAT-14, FEAT-22, FEAT-23** | Fencing enforced at OS layer; commands run in `os.setsid` process groups. | 100% Covered |
| **PRD §1** | Deterministic observability & $0-cost token spend via mock provider | **FEAT-02, FEAT-12, FEAT-60** | Complete test suite passes offline via `MockLLMProvider` with $0 token spend. | 100% Covered |
| **PRD §2** | Downstream Application 1: Enterprise Coding Agent (bash, edit, git, glob, grep) | **FEAT-13..21, FEAT-27..30, FEAT-59** | Core coding primitives and CLI REPL enable multi-file autonomous refactoring. | 100% Covered |
| **PRD §2** | Downstream Application 2: Enterprise RAG Platform (`BaseTool` extensibility) | **FEAT-06, FEAT-08, FEAT-11** | Custom RAG tools (`HybridSearch`, `NLIVerify`) inherit Pydantic `BaseTool`. | 100% Covered |
| **PRD §2** | Downstream Application 3: DevOps & SRE Agent (subprocess, timeouts, log audit) | **FEAT-13, FEAT-14, FEAT-34, FEAT-41** | Long-running diagnostics run safely with output offloading and $<50\text{ms}$ kill SLA. | 100% Covered |
| **PRD §3.1** | Dual-Message Architecture (`AgentMessage` vs `LLMWireMessage`) | **FEAT-03, FEAT-47, FEAT-48** | Internal rich DAG is decoupled from third-party vendor wire schemas. | 100% Covered |
| **PRD §3.1** | In-flight steering queue (`agent.steer(msg)`) dequeued on step boundary | **FEAT-04** | User guidance injected mid-flight appears in subsequent turn prompt. | 100% Covered |
| **PRD §3.1** | Mid-stream cancellation (`agent.abort()`) with instant subprocess SIGKILL | **FEAT-05, FEAT-14** | Thread-safe abort halts streams and kills process groups in $< 50\text{ms}$. | 100% Covered |
| **PRD §3.1** | Dual persistence: JSONL streaming (`SessionStore`) + SQLite WAL branching | **FEAT-52, FEAT-53, FEAT-54, FEAT-55** | Append-only JSONL logging and SQLite DAG branching without turn re-execution. | 100% Covered |
| **PRD §3.1** | Deterministic JSON Healing Pre-pass (`JSONRepairEngine`) | **FEAT-07** | Auto-strips markdown fences, heals trailing commas, unquoted keys, and unclosed braces. | 100% Covered |
| **PRD §3.2** | SHA-256 session auto-delta fingerprinting & `--full` reset | **FEAT-35** | Omits unchanged sections in uncompacted turns; cuts context duplication 40–60%. | 100% Covered |
| **PRD §3.2** | Must vs Should budget partitioning with `TokenOverrunWarning` event | **FEAT-36** | `Must` channels never truncated; emits `TokenOverrunWarning` if budget exceeded. | 100% Covered |
| **PRD §3.2** | Tool output disk offloading ($> 10,000$ chars to `/tmp/agent_outputs/`) | **FEAT-34** | Outputs $> 10\text{k}$ chars spooled to disk with $<1,500$ char tail snippet + pointer. | 100% Covered |
| **PRD §3.2** | Token budgeting & sliding-window compaction at 80% context window | **FEAT-36, FEAT-37** | Summarizes older history while preserving system prompt and recent turns. | 100% Covered |
| **PRD §3.3** | Strict Pydantic v2 tool contracts with automated JSON Schema export | **FEAT-06** | Generates compliant JSON Schema with required, type, and description fields. | 100% Covered |
| **PRD §3.3** | Two-Tier Progressive Tool Disclosure (Tier 1 core vs Tier 2 deferred) | **FEAT-08** | Initial footprint limited to 8 core primitives (~1,500 tokens). | 100% Covered |
| **PRD §3.3** | Two Activation Pathways: `skill(name)` frontmatter & `tool_search(query)` | **FEAT-09, FEAT-40** | Mounts specialized tool suites into active schema dynamically at runtime. | 100% Covered |
| **PRD §3.3** | Turn-level schema diffing & eviction back to Tier 1 on finish | **FEAT-10, FEAT-43** | Diffs active tool set and evicts temporary tools upon subtask completion. | 100% Covered |
| **PRD §3.3** | Dual execution modes: parallel (`asyncio.gather`) vs sequential barrier | **FEAT-11** | Non-mutating read tools run concurrently; mutating tools run serially behind barrier. | 100% Covered |
| **PRD §3.3** | Early termination signaling (`terminate: true`) | **FEAT-44** | Skips follow-up LLM step and yields control immediately to caller. | 100% Covered |
| **PRD §3.4** | `HostSubprocessSandbox` (`os.setsid`, timeout, secret scrubbing, 30k char cap) | **FEAT-13, FEAT-14, FEAT-15** | Dedicated process groups, $<50\text{ms}$ kill SLA, env scrubbing, and output caps. | 100% Covered |
| **PRD §3.4** | `DockerContainerSandbox` (hardware limits, cap-drop, network isolation) | **FEAT-16** | Ephemeral container with `--cpus`, `--memory`, `--cap-drop=ALL` and auto-cleanup. | 100% Covered |
| **PRD §3.5** | Filesystem Suite (`read` pagination, `write` atomic swap, `edit` unique match, `glob`, `grep`) | **FEAT-17, FEAT-18, FEAT-19, FEAT-20, FEAT-21** | Atomic temp swaps, unique string match safety, gitignore filtering, and ripgrep. | 100% Covered |
| **PRD §3.6** | Git Suite (`git_status`, `git_diff`, `git_commit`, `git_branch`, `git_checkout`) | **FEAT-27, FEAT-28, FEAT-29, FEAT-30** | Working tree inspection, unified diffs, conventional commits, branch management. | 100% Covered |
| **PRD §3.7** | Three permission modes: `DEFAULT` (interactive approval), `AUTO`, `PLAN` (read-only) | **FEAT-22, FEAT-26** | Mutating actions prompt in `DEFAULT`, automate in `AUTO`, and block in `PLAN`. | 100% Covered |
| **PRD §3.7** | Path-level rules (`os.path.realpath`, workspace containment, `.env` deny regex) | **FEAT-23, FEAT-24** | Directory traversal and sensitive file access blocked with fail-closed security. | 100% Covered |
| **PRD §3.7** | Command blocklist engine (`rm -rf /`, `mkfs`, `dd`, fork bombs) | **FEAT-25** | Catastrophic commands intercepted and rejected prior to process spawning. | 100% Covered |
| **PRD §3.8** | Four-Stage Lifecycle Hooks (`prepare`, `before`, `after`, `finish`) | **FEAT-43, FEAT-44** | Interceptors modify context, inspect/block tool calls, sanitize results, and steer turns. | 100% Covered |
| **PRD §3.9** | Sub-agent spawning with isolated context windows & clean summaries | **FEAT-45** | Child agent runs independently with zero context pollution in parent. | 100% Covered |
| **PRD §3.10**| Model Context Protocol (MCP) Client over `stdio` and `sse` transports | **FEAT-41, FEAT-42** | Compliant with MCP v1.0 spec; mounts external resources and tools dynamically. | 100% Covered |
| **PRD §3.11**| Dynamic Skill Loader (`SKILL.md` parser, discovery paths, tool bundling) | **FEAT-38, FEAT-39, FEAT-40** | Discovers in `~/.agent-harness/skills` and `.skills`; mounts bundled tools. | 100% Covered |
| **PRD §3.12**| Multi-provider abstraction (`OpenAIProvider`, `AnthropicProvider`, `OllamaProvider`) | **FEAT-46, FEAT-49, FEAT-50, FEAT-51** | Unified streaming interface across OpenAI, Anthropic (with thinking tokens), Ollama. | 100% Covered |
| **PRD §3.13**| Dynamic tool loading efficiency economics ($\ge 80\%$ token reduction) | **FEAT-08, FEAT-39, FEAT-60** | Turn 1 overhead reduced from 14k tokens down to ~1,500 tokens. | 100% Covered |
| **PRD §3.14**| Prompt-Cache Alignment (Static-Head / Dynamic-Tail, `cache_control` breakpoint) | **FEAT-48** | Static guidelines & Tier-1 tools achieve $\ge 99\%$ cache hit rate across turns. | 100% Covered |
| **PRD §3.14**| Paired Comparative Evals (A/B cohort runner, alternating arms, rootless docker, lift $\Delta$) | **FEAT-56, FEAT-57, FEAT-58** | Paired arms, alternating order, deterministic judges, and pass rate lift math. | 100% Covered |
| **PRD §3.15**| DeepSeek UX Gates (`ask_user_question`, `present`, `todo_write`) & `ToolResultPruner` | **FEAT-31, FEAT-32, FEAT-33, FEAT-37** | Structured clarification, deliverable presentation, atomic task list, output pruning. | 100% Covered |
| **PRD §4** | All 11 Typed Events (`agent_start`, `turn_start`, `token`, `tool_end`, etc.) | **FEAT-02** | Complete discriminated union matching PRD §4 timing and payload specifications. | 100% Covered |
| **PRD §5 #1**| Loop Latency SLA: Harness orchestration overhead $< 5.0\text{ ms}$ per turn | **FEAT-01, FEAT-60** | Benchmarked and asserted in automated performance suite (`benchmarks/`). | 100% Covered |
| **PRD §5 #2**| Memory Footprint SLA: Base SDK footprint $< 100\text{ MB}$ RSS | **FEAT-60** | Benchmarked in packaging CI workflow. | 100% Covered |
| **PRD §5 #3**| Subprocess Kill SLA: Process group termination $< 50\text{ ms}$ on timeout/abort | **FEAT-14, FEAT-60** | Verified via `test_sandbox_host.py` and `bench_process_kill.py`. | 100% Covered |
| **PRD §5 #4**| Token Savings SLA: $\ge 80\%$ token reduction on turn 1 | **FEAT-08, FEAT-60** | Verified via `bench_token_savings.py`. | 100% Covered |
| **PRD §5 #5**| Prompt Cache SLA: $\ge 99\%$ cache hit rate across consecutive turns | **FEAT-48, FEAT-60** | Verified via Anthropic cache control assertions. | 100% Covered |
| **PRD §5 #6**| Zero-Token Testing SLA: 100% of test suite runs offline via `MockLLMProvider` | **FEAT-12, FEAT-60** | 100% test suite runs with 0 API tokens spent. | 100% Covered |

---
*(Maintained under ADR 0000)*
