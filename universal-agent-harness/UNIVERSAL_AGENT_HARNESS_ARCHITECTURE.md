# Universal Base Agent Harness
# SYSTEM ARCHITECTURE & TECHNICAL DESIGN (TAD)

**Document Version:** 1.0.0  
**Target Product:** Universal Base Agent Harness SDK (`agent-harness`)  
**Status:** Approved Architecture  
**Companion Documents:**
- `UNIVERSAL_AGENT_HARNESS_PRD.md` (Product Requirements Document v1.0.0)

---

## 1. System Architecture Overview

The **Universal Base Agent Harness** is structured as an in-process, modular library with zero external heavyweight dependencies. It orchestrates the lifecycle between LLMs, tool execution, sandboxed bash environments, and caller interfaces.

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                 UNIVERSAL AGENT HARNESS BOUNDARY                                 │
│                                                                                                  │
│   ┌────────────────────────┐      ┌────────────────────────┐      ┌──────────────────────────┐   │
│   │ Stateful Agent Engine  │      │ Lifecycle Hook Manager │      │ Tool Dispatcher & Loadout│   │
│   │ • Message DAG History  │◄────►│ • prepare_request      │◄────►│ • Dynamic Lazy Loading   │   │
│   │ • SQLite WAL Branching │      │ • before_tool_call     │      │ • ToolCatalog & Search   │   │
│   │ • Steering & Abort     │      │ • after_tool_call      │      │ • JSON Healing Pre-pass  │   │
│   │ • Auto-Delta SHA-256   │      │ • finish_turn          │      │ • Parallel / Sequential  │   │
│   │ • Checkpoint Resume    │      │ • Tool Result Pruning  │      │ • Present Deliverable    │   │
│   └───────────┬────────────┘      └────────────────────────┘      └────────────┬─────────────┘   │
│               │                                                                │                 │
│               ▼                                                                ▼                 │
│   ┌────────────────────────┐      ┌────────────────────────┐      ┌──────────────────────────┐   │
│   │ Model Provider Layer   │      │ Governance & Safety    │      │ Pluggable Sandboxes      │   │
│   │ • Prompt-Cache Aligner │      │ • AGENTS.md Priority   │      │ • Host Subprocess (setsid)│   │
│   │ • OpenAI / Anthropic   │      │ • Default / Auto / Plan│      │ • Docker Container (Cloud)│   │
│   │ • Ollama / vLLM        │      │ • Path Rules & Deny Rgx│      │ • Atomic Filesystem      │   │
│   │ • Paired Evals Runner  │      │ • Must/Should Budget   │      │ • Git Suite Suite        │   │
│   │ • Ask User Questions   │      │ • Interactive Approver │      │ • MCP Client (stdio/sse) │   │
│   └────────────────────────┘      └────────────────────────┘      └──────────────────────────┘   │
└──────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Core Class & Interface Specifications

### 2.1 The Agent Loop (`agent_harness.engine.agent`)

```python
class Agent:
    """The central stateful execution engine."""
    
    def __init__(
        self,
        model: BaseLLMProvider,
        tools: List[BaseTool],
        system_prompt: str,
        permission_mode: PermissionMode = PermissionMode.DEFAULT,
        hooks: Optional[AgentHooks] = None,
        max_turns: int = 50,
        context_budget: int = 128_000,
    ):
        self.model = model
        self.tool_registry = ToolRegistry(tools)
        self.system_prompt = system_prompt
        self.permission_checker = PermissionChecker(mode=permission_mode)
        self.hooks = hooks or AgentHooks()
        self.max_turns = max_turns
        self.context_budget = context_budget
        
        self.messages: List[AgentMessage] = []
        self._steering_queue: asyncio.Queue[str] = asyncio.Queue()
        self._abort_event: asyncio.Event = asyncio.Event()
        self._is_running: bool = False

    async def prompt(self, user_input: str) -> AsyncGenerator[AgentEvent, None]:
        """Runs the agent loop, yielding real-time events until completion."""
        ...

    def steer(self, guidance: str) -> None:
        """Injects user guidance while tools are running to steer next turn."""
        self._steering_queue.put_nowait(guidance)

    def abort(self) -> None:
        """Signals immediate termination of active token streaming and subprocesses."""
        self._abort_event.set()
```

### 2.2 Tool Abstraction & Registry (`agent_harness.tools.base`)

```python
class ToolExecutionContext:
    """Contextual metadata injected into every tool execution."""
    session_id: str
    turn_index: int
    working_directory: Path
    permission_mode: PermissionMode
    abort_event: asyncio.Event
    on_update: Optional[Callable[[str], Awaitable[None]]] = None

class BaseTool(ABC):
    """Abstract base class for all tools."""
    name: str
    description: str
    input_schema: Type[BaseModel]
    execution_mode: Literal["parallel", "sequential"] = "parallel"

    @abstractmethod
    async def execute(self, params: BaseModel, context: ToolExecutionContext) -> ToolResult:
        """Executes the tool with validated Pydantic parameters."""
        ...

    def to_json_schema(self) -> Dict[str, Any]:
        """Generates OpenAI/Anthropic compatible function schema."""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.input_schema.model_json_schema()
        }
```

### 2.3 Pluggable Sandbox Backends (`agent_harness.sandbox`)

```python
class BaseSandboxBackend(ABC):
    """Abstract interface for execution sandboxes."""
    @abstractmethod
    async def execute_command(
        self,
        command: str,
        timeout_ms: Optional[int] = None,
        abort_event: Optional[asyncio.Event] = None
    ) -> CommandOutput: ...

    @abstractmethod
    async def copy_in(self, local_src: Path, remote_dst: str) -> None: ...

    @abstractmethod
    async def copy_out(self, remote_src: str, local_dst: Path) -> None: ...

class HostSubprocessSandbox(BaseSandboxBackend):
    """Local development sandbox with POSIX process group isolation."""
    DEFAULT_TIMEOUT_MS: int = 30_000
    MAX_OUTPUT_CHARS: int = 30_000

    def __init__(self, workdir: Path, allowed_env_vars: Optional[List[str]] = None):
        self.workdir = workdir
        self.allowed_env_vars = allowed_env_vars or ["PATH", "HOME", "LANG", "TERM"]

    async def execute_command(
        self,
        command: str,
        timeout_ms: Optional[int] = None,
        abort_event: Optional[asyncio.Event] = None
    ) -> CommandOutput:
        timeout_sec = (timeout_ms or self.DEFAULT_TIMEOUT_MS) / 1000.0
        clean_env = {k: os.environ[k] for k in self.allowed_env_vars if k in os.environ}
        clean_env["PWD"] = str(self.workdir)

        proc = await asyncio.create_subprocess_shell(
            command,
            cwd=str(self.workdir),
            env=clean_env,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            preexec_fn=os.setsid  # POSIX process group isolation
        )

        try:
            stdout_data, stderr_data = await asyncio.wait_for(
                proc.communicate(),
                timeout=timeout_sec
            )
        except (asyncio.TimeoutError, asyncio.CancelledError):
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            raise SandboxTimeoutError(f"Command timed out after {timeout_sec}s")

        return self._format_output(proc.returncode, stdout_data, stderr_data)

class DockerContainerSandbox(BaseSandboxBackend):
    """Zero-trust ephemeral container sandbox for enterprise multi-tenant cloud execution."""
    def __init__(self, image: str = "python:3.11-slim", cpu_limit: float = 2.0, mem_limit: str = "2g"):
        self.image = image
        self.cpu_limit = cpu_limit
        self.mem_limit = mem_limit
        self.container_id: Optional[str] = None
        ...
```

### 2.4 Governance & Permission Gate (`agent_harness.permissions.checker`)

```python
class PermissionMode(str, Enum):
    DEFAULT = "default"  # Interactive prompt on write/execute
    AUTO = "auto"        # Fully automated execution within sandbox bounds
    PLAN = "plan"        # Read-only planning mode

class PermissionChecker:
    """Enforces multi-level security, path boundaries, and command safety."""
    
    def __init__(
        self,
        mode: PermissionMode = PermissionMode.DEFAULT,
        workspace_root: Path = Path("."),
        denied_paths: Optional[List[str]] = None,
        denied_commands: Optional[List[str]] = None
    ):
        self.mode = mode
        self.workspace_root = workspace_root.resolve()
        self.denied_paths = denied_paths or [
            "**/.env*", "**/id_rsa*", "**/*.pem", "/etc/**", "/var/**"
        ]
        self.denied_commands = [
            re.compile(pattern) for pattern in (denied_commands or [
                r"\brm\s+-rf\s+/",
                r"\bmkfs\b",
                r"\bdd\s+if=",
                r"\bDROP\s+DATABASE\b",
                r":\(\)\s*\{\s*:\|:&\s*\};:"  # Fork bomb
            ])
        ]

    def check_tool_permission(self, tool_name: str, params: Dict[str, Any]) -> PermissionDecision:
        if self.mode == PermissionMode.PLAN and tool_name in ["write", "edit", "bash", "git_commit"]:
            return PermissionDecision(allowed=False, reason="Plan mode forbids mutating operations.")

        # Path boundary checks
        if "file_path" in params:
            target = (self.workspace_root / params["file_path"]).resolve()
            if not str(target).startswith(str(self.workspace_root)):
                return PermissionDecision(allowed=False, reason="Path escapes workspace sandbox.")
            for denied in self.denied_paths:
                if fnmatch.fnmatch(str(target), denied):
                    return PermissionDecision(allowed=False, reason=f"Access to '{denied}' is forbidden.")

        # Bash command blocklist checks
        if tool_name == "bash" and "command" in params:
            for pattern in self.denied_commands:
                if pattern.search(params["command"]):
                    return PermissionDecision(allowed=False, reason="Command matches destructive blocklist pattern.")

        return PermissionDecision(allowed=True)
```

### 2.5 Dynamic Tool Loadout & Catalog Manager (Lazy Loading)

```python
class ToolCatalog:
    """Central repository of all registered tools (both active and deferred)."""
    
    def __init__(self):
        self._catalog: Dict[str, BaseTool] = {}
        self._categories: Dict[str, List[str]] = defaultdict(list)

    def register(self, tool: BaseTool, category: str = "general") -> None:
        self._catalog[tool.name] = tool
        self._categories[category].append(tool.name)

    def search(self, query: str) -> List[BaseTool]:
        """Simple keyword matching across tool names and descriptions."""
        tokens = set(query.lower().split())
        matches = []
        for tool in self._catalog.values():
            haystack = f"{tool.name} {tool.description}".lower()
            if any(tok in haystack for tok in tokens):
                matches.append(tool)
        return matches

class DynamicToolLoadoutManager:
    """Manages the progressive disclosure of tools: Tier 1 Primitives vs Tier 2 Deferred."""

    TIER_1_CORE_NAMES = {"bash", "read", "write", "edit", "glob", "grep", "skill", "tool_search"}

    def __init__(self, catalog: ToolCatalog):
        self.catalog = catalog
        self.active_tools: Dict[str, BaseTool] = {}
        self._prior_declared_names: Set[str] = set()
        self._initialize_tier_1()

    def _initialize_tier_1(self) -> None:
        for name in self.TIER_1_CORE_NAMES:
            tool = self.catalog.get(name)
            if tool:
                self.active_tools[name] = tool

    def mount_tools(self, tool_names: List[str]) -> List[str]:
        """Lazily mounts deferred tools into the active tool schema."""
        mounted = []
        for name in tool_names:
            if name not in self.active_tools and (tool := self.catalog.get(name)):
                self.active_tools[name] = tool
                mounted.append(name)
        return mounted

    def evict_tools(self, tool_names: List[str]) -> List[str]:
        """Evicts unneeded Tier 2 tools, protecting context window."""
        evicted = []
        for name in tool_names:
            if name in self.active_tools and name not in self.TIER_1_CORE_NAMES:
                del self.active_tools[name]
                evicted.append(name)
        return evicted

    def diff_declared_schemas(self) -> Tuple[bool, List[Dict[str, Any]]]:
        """Returns whether the loadout changed and the current JSON schemas."""
        current_names = set(self.active_tools.keys())
        changed = current_names != self._prior_declared_names
        self._prior_declared_names = current_names
        schemas = [tool.to_json_schema() for tool in self.active_tools.values()]
        return changed, schemas
```

### 2.6 Event-Sourced SessionStore & Deterministic JSON Repair Engine

```python
class SessionStore:
    """Appends immutable JSONL events to disk for durable disaster recovery and resumption."""
    
    def __init__(self, storage_dir: Path = Path("~/.agent-harness/sessions").expanduser()):
        self.storage_dir = storage_dir
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def append_event(self, session_id: str, event: AgentEvent) -> None:
        log_file = self.storage_dir / f"{session_id}.jsonl"
        with log_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event.model_dump(), default=str) + "\n")

    def load_transcript(self, session_id: str) -> List[AgentMessage]:
        log_file = self.storage_dir / f"{session_id}.jsonl"
        if not log_file.exists():
            raise FileNotFoundError(f"Session '{session_id}' not found.")
        messages: List[AgentMessage] = []
        with log_file.open("r", encoding="utf-8") as f:
            for line in f:
                data = json.loads(line)
                if data.get("type") == "message_end":
                    messages.append(AgentMessage(**data["payload"]))
        return messages

class JSONRepairEngine:
    """Pre-processes and heals minor JSON syntax flaws emitted by LLMs."""
    
    @staticmethod
    def repair(raw_text: str) -> Dict[str, Any]:
        text = raw_text.strip()
        # Strip markdown fences: ```json ... ```
        if text.startswith("```"):
            text = re.sub(r"^```[a-zA-Z]*\n?", "", text)
            text = re.sub(r"\n?```$", "", text).strip()
        # Remove trailing commas: {"a": 1,} -> {"a": 1}
        text = re.sub(r",\s*([\]}])", r"\1", text)
        # Quote unquoted keys: {key: "val"} -> {"key": "val"}
        text = re.sub(r'([{\s,])([a-zA-Z0-9_]+):', r'\1"\2":', text)
        
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            # Fallback balance brackets
            open_braces = text.count("{") - text.count("}")
            open_brackets = text.count("[") - text.count("]")
            text = text + ("}" * max(0, open_braces)) + ("]" * max(0, open_brackets))
            return json.loads(text)
```

### 2.7 SQLite WAL Session Backend with Tree-Branching (`agent_harness.engine.sqlite_session`)

```python
class SqliteSessionBackend:
    """ACID-compliant session storage supporting tree-branching, forking, and WAL snapshots."""
    
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("PRAGMA journal_mode = WAL;")
            conn.execute("PRAGMA synchronous = NORMAL;")
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS branches (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL UNIQUE,
                    head_turn_id TEXT,
                    created_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS turns (
                    id TEXT PRIMARY KEY,
                    branch_id TEXT NOT NULL,
                    parent_turn_id TEXT,
                    turn_index INTEGER NOT NULL,
                    role TEXT NOT NULL,
                    payload JSON NOT NULL,
                    created_at REAL NOT NULL,
                    FOREIGN KEY(branch_id) REFERENCES branches(id)
                );
            """)

    def create_branch(self, name: str, fork_turn_id: Optional[str] = None) -> str:
        branch_id = uuid.uuid4().hex
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO branches (id, name, head_turn_id, created_at) VALUES (?, ?, ?, ?)",
                (branch_id, name, fork_turn_id, time.time())
            )
        return branch_id

    def append_turn(self, branch_id: str, turn: AgentMessage, parent_id: Optional[str] = None) -> str:
        turn_id = uuid.uuid4().hex
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO turns (id, branch_id, parent_turn_id, turn_index, role, payload, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (turn_id, branch_id, parent_id, turn.turn_index, turn.role.value, json.dumps(turn.model_dump()), time.time())
            )
            conn.execute("UPDATE branches SET head_turn_id = ? WHERE id = ?", (turn_id, branch_id))
        return turn_id
```

### 2.8 Auto-Delta Context Compiler (`agent_harness.context.auto_delta`)

```python
class AutoDeltaContextCompiler:
    """Calculates SHA-256 slice fingerprints and enforces Must vs Should budget partitioning."""
    
    def __init__(self, token_limit: int = 100_000):
        self.token_limit = token_limit
        self.injected_hashes: Dict[str, str] = {}

    def compile_payload(
        self,
        must_sources: Dict[str, str],
        should_sources: Dict[str, str],
        force_full: bool = False
    ) -> Tuple[str, List[str]]:
        """Compiles prompt while omitting unchanged sections and trimming Should sources on budget overrun."""
        emitted_parts = []
        omitted_keys = []
        
        # 1. Process MUST sources (Always kept)
        for key, text in must_sources.items():
            curr_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
            if not force_full and self.injected_hashes.get(key) == curr_hash:
                omitted_keys.append(key)
                continue
            self.injected_hashes[key] = curr_hash
            emitted_parts.append(text)

        # 2. Process SHOULD sources (Budget dependent)
        curr_tokens = sum(len(p) // 4 for p in emitted_parts)
        for key, text in should_sources.items():
            est_tokens = len(text) // 4
            if curr_tokens + est_tokens > self.token_limit:
                omitted_keys.append(f"{key} (budget_exceeded)")
                continue
            curr_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
            if not force_full and self.injected_hashes.get(key) == curr_hash:
                omitted_keys.append(key)
                continue
            self.injected_hashes[key] = curr_hash
            emitted_parts.append(text)
            curr_tokens += est_tokens

        return "\n\n".join(emitted_parts), omitted_keys
```

---

## 3. End-to-End Sequence Diagrams

### 3.1 The Agent Tool Execution Cycle

```mermaid
sequenceDiagram
    autonumber
    actor Caller as Caller (CLI / Web / API)
    participant Agent as Agent Execution Loop
    participant Hooks as Lifecycle Hooks
    participant Perm as Permission Gate
    participant LLM as BaseLLMProvider
    participant Tool as Tool Registry & Sandbox

    Caller->>Agent: prompt(user_query)
    Agent-->>Caller: event: agent_start
    
    loop Turn Execution (turns < max_turns)
        Agent-->>Caller: event: turn_start
        Agent->>Hooks: prepare_request(context)
        Hooks-->>Agent: transformed_context

        Agent->>LLM: stream(messages, tools)
        loop Token Streaming
            LLM-->>Agent: Token Delta
            Agent-->>Caller: event: token (delta)
        end
        LLM-->>Agent: ToolCall(name, args)
        Agent-->>Caller: event: message_end

        Agent->>Hooks: before_tool_call(tool_call)
        Agent->>Perm: check_permission(tool_call)
        
        alt Permission Denied
            Perm-->>Agent: Denied (Reason)
            Agent->>Agent: Append ToolResult(error=Reason)
        else Permission Granted
            Agent-->>Caller: event: tool_start(name)
            Agent->>Tool: execute(args, context)
            Tool-->>Agent: ToolResult(output)
            Agent->>Hooks: after_tool_call(result)
            Agent-->>Caller: event: tool_end(output)
            Agent->>Agent: Append ToolResult to History
        end

        Agent->>Hooks: finish_turn(turn)
        Agent-->>Caller: event: turn_end
        opt Model Finished (stop_reason != "tool_use")
            break
        end
    end

    Agent-->>Caller: event: agent_end(completed)
```

### 3.2 In-Flight Steering & Abort Sequence

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Caller
    participant Agent as Agent Loop
    participant Tool as Running Subprocess Tool

    User->>Agent: prompt("Run extensive audit")
    Agent->>Tool: execute(long_running_script)

    par User Steers Execution
        User->>Agent: steer("Skip tests, only check linting")
        Agent->>Agent: Queue guidance in _steering_queue
    and Subprocess Running
        Tool-->>Agent: Tool Result (Linting & Tests)
    end

    Agent->>Agent: Dequeue steering guidance
    Agent->>Agent: Inject System/User guidance message
    Agent->>Agent: Next Turn follows updated user guidance!

    opt User Clicks Abort
        User->>Agent: abort()
        Agent->>Agent: Set _abort_event
        Agent->>Tool: os.killpg(SIGKILL) (Terminate Process Group)
        Agent-->>User: event: agent_end(cancelled)
    end
```

### 3.3 Dynamic Lazy Tool Discovery & Mounting Sequence

```mermaid
sequenceDiagram
    autonumber
    actor User as User
    participant Agent as Agent Execution Loop
    participant Loadout as Dynamic Loadout Manager
    participant LLM as BaseLLMProvider
    participant SkillTool as Skill Meta-Tool
    participant SearchTool as Tool Search Meta-Tool

    Note over Agent,Loadout: Initial State: Tier 1 Primitives Only (~1,500 tokens)
    User->>Agent: "Create a new branch and commit my changes"
    
    Agent->>LLM: Stream prompt with Tier 1 tools
    LLM-->>Agent: ToolCall: skill(name="git-workflow")
    
    Agent->>SkillTool: execute("git-workflow")
    SkillTool-->>Loadout: Parse SKILL.md frontmatter -> tools: [git_status, git_diff, git_commit]
    Loadout->>Loadout: mount_tools(["git_status", "git_diff", "git_commit"])
    SkillTool-->>Agent: ToolResult: "Skill loaded. Mounted 3 git tools."

    Note over Agent: Next Turn: Tool Schemas Diff Detected!
    Agent->>LLM: Stream next turn with NEW mounted Git tools
    LLM-->>Agent: ToolCall: git_status()
    Agent->>Agent: Execute git_status() cleanly!
```

### 3.4 Event-Sourced Session Resumption Flow

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Client
    participant Store as SessionStore (JSONL)
    participant Agent as Agent Loop
    participant LLM as BaseLLMProvider

    Note over Agent: Session was interrupted at Turn 14 due to network blip
    User->>Agent: Agent.resume("session-xyz")
    Agent->>Store: load_transcript("session-xyz")
    Store-->>Agent: Replayed 14 turns of AgentMessages & Tier-2 tool states
    Agent->>Agent: Rehydrate exact state without re-running prior turns!
    
    User->>Agent: prompt("Continue where you left off")
    Agent->>LLM: Stream prompt starting from Turn 15
    LLM-->>Agent: Continues seamlessly!
```

### 3.5 Paired Comparative Behavioral Evaluation Flow

```mermaid
sequenceDiagram
    autonumber
    actor CI as CI / Runner
    participant Planner as Cohort Planner
    participant Docker as Rootless Docker Runner
    participant Judge as Deterministic State Judge
    participant Reporter as Lift & Delta Reporter

    CI->>Planner: Plan cohort: [Task1, Task2] x [Control, Treatment] x 3 reps
    Planner-->>CI: Planned execution schedule (alternating arm order)
    
    loop For each Paired Arm
        CI->>Docker: Run Arm A (Control: without_skills)
        Docker-->>Judge: Final files, exit codes, git diff
        Judge-->>Reporter: Score Arm A
        
        CI->>Docker: Run Arm B (Treatment: with_skills)
        Docker-->>Judge: Final files, exit codes, git diff
        Judge-->>Reporter: Score Arm B
    end

    Reporter->>Reporter: Compute Lift % (Δ), Token Delta, Latency Delta
    Reporter-->>CI: Pass/Fail CI Gate (Withhold headline lift if any arm is blocked)
```

---

## 4. State Machines

### 4.1 Agent Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle: Initialize
    Idle --> Running: prompt() Received
    
    Running --> StreamingModel: Dispatch to LLM
    StreamingModel --> ExecutingTools: Tool Call Received
    StreamingModel --> Complete: Natural Finish (stop_reason="stop")
    StreamingModel --> Aborted: abort() Triggered
    
    ExecutingTools --> Steered: Guidance Queued in Steering Queue
    Steered --> StreamingModel: Next Turn Injected with Guidance
    
    ExecutingTools --> StreamingModel: Tools Complete & Result Appended
    ExecutingTools --> Aborted: abort() Triggered / Subprocess Killed
    
    Complete --> Idle: Emit agent_end(completed)
    Aborted --> Idle: Emit agent_end(cancelled)
```

---

## 5. Security & Isolation Architecture

1. **Path Traversal Containment**: All file operations canonicalize paths via `os.path.realpath()` and verify that the target path remains prefixed by `workspace_root`. Symlink attacks attempting to escape to `/etc/passwd` or root volumes are rejected with `PathEscapeError`.
2. **Subprocess Process Group Fencing**: All shell commands are spawned in a distinct POSIX session (`os.setsid`). When a command times out or is aborted, `os.killpg()` guarantees every descendant process is cleanly terminated, preventing background cryptocurrency miners or lingering server daemons.
3. **Environment Variable Scrubbing**: Subprocesses never inherit raw host environment variables. API keys (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `AWS_SECRET_ACCESS_KEY`) are stripped by default, preventing malicious code or prompt injection from exfiltrating credentials via `env` or `curl`.

---
*(End of Universal Base Agent Harness System Architecture — v1.0.0)*
