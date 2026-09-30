# Universal Base Agent Harness
# SYSTEM DESIGN DOCUMENT (SDD)

**Document Version:** 1.0.0  
**Target Product:** Universal Base Agent Harness SDK (`agent-harness`)  
**Status:** Approved System Design  
**Standard:** Detailed Class Specifications, Algorithms & Sequence Diagrams  
**Architectural References:**
- `@earendil-works/pi-agent-core` (Lifecycle hooks, steering, turn finalization)
- `HKUDS/OpenHarness` (Permissions checker, path rules, skills parser)
- `strands-agents/harness-sdk` (Model portability, lifecycle controls)
- `langchain-ai/deepagents` (Sub-agents with isolated contexts, tool output offloader)

---

## 1. System Design Overview

The Universal Base Agent Harness executes autonomous agents through an event-driven coroutine loop. It enforces complete isolation between the agent's internal state, tool execution sandboxes, and LLM wire communication.

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                   AGENT HARNESS EVENT PIPELINE                                   │
├──────────────────────────────────────────────────────────────────────────────────────────────────┤
│ User Input                                                                                       │
│     │                                                                                            │
│     ▼                                                                                            │
│ [ Agent Loop: turn_start ]                                                                       │
│     │                                                                                            │
│     ├─► 1. transformContext() ──► Prune history & offload large prior outputs to disk            │
│     │                                                                                            │
│     ├─► 2. prepareRequest()   ──► Install canonical context & inject skills / RAG headers        │
│     │                                                                                            │
│     ├─► 3. LLM Provider       ──► Stream tokens & parse tool_use calls                           │
│     │                                                                                            │
│     ├─► 4. beforeToolCall()   ──► Permission gate (default/auto/plan) & path boundary checks     │
│     │                                                                                            │
│     ├─► 5. Tool Execution     ──► Subprocess Sandbox / Filesystem / Git / MCP / Sub-agent        │
│     │                                                                                            │
│     ├─► 6. afterToolCall()    ──► Tool output disk offloader (>10k chars) & sanitize telemetry   │
│     │                                                                                            │
│     └─► 7. finishTurn()       ──► Check continue/end actions, poll steering, or emit turn_end    │
└──────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Core Class & Interface Specifications

### 2.1 Dual-Message Data Model & Context Pipeline

```python
from enum import Enum
from pathlib import Path
from typing import Any, Awaitable, Callable, Dict, List, Literal, Optional, Set, Type, Union
from pydantic import BaseModel, Field

class MessageRole(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL_RESULT = "tool_result"
    NOTIFICATION = "notification"  # Internal UI event, filtered from LLM wire

class ToolCall(BaseModel):
    id: str
    name: str
    arguments: Dict[str, Any]

class AgentMessage(BaseModel):
    """Rich internal message representation with metadata."""
    role: MessageRole
    content: str
    tool_calls: Optional[List[ToolCall]] = None
    tool_call_id: Optional[str] = None
    timestamp: float = Field(default_factory=lambda: time.time())
    metadata: Dict[str, Any] = Field(default_factory=dict)

class LLMWireMessage(BaseModel):
    """Strict message schema dispatched over the wire to LLM APIs."""
    role: Literal["system", "user", "assistant", "tool"]
    content: Optional[str] = None
    tool_calls: Optional[List[Dict[str, Any]]] = None
    tool_call_id: Optional[str] = None
```

### 2.2 Context Manager & Tool Output Disk Offloader (`context/manager.py`)

```python
class ContextManager:
    """Manages context window budgeting, sliding window compaction, and tool output offloading."""
    
    OUTPUT_OFFLOAD_THRESHOLD_CHARS: int = 10_000
    OFFLOAD_DIR: Path = Path("/tmp/agent_harness/outputs")

    def __init__(self, model_context_limit: int = 128_000, safety_margin: float = 0.20):
        self.max_tokens = int(model_context_limit * (1.0 - safety_margin))
        self.OFFLOAD_DIR.mkdir(parents=True, exist_ok=True)

    def offload_large_output(self, tool_name: str, output: str) -> str:
        """If tool output exceeds threshold, saves to disk and returns an abbreviated pointer."""
        if len(output) <= self.OUTPUT_OFFLOAD_THRESHOLD_CHARS:
            return output
            
        output_id = f"{tool_name}_{uuid.uuid4().hex[:8]}.txt"
        file_path = self.OFFLOAD_DIR / output_id
        file_path.write_text(output, encoding="utf-8")
        
        tail_snippet = output[-1500:]
        return (
            f"[TOOL OUTPUT TRUNCATED: Output length {len(output)} chars exceeds context threshold.\n"
            f"Full raw output saved to disk: '{file_path}'.\n"
            f"Tail output preview:\n{tail_snippet}]"
        )

    def convert_to_llm(self, messages: List[AgentMessage]) -> List[LLMWireMessage]:
        """Filters internal UI messages and transforms AgentMessages to strict wire format."""
        wire: List[LLMWireMessage] = []
        for msg in messages:
            if msg.role == MessageRole.NOTIFICATION:
                continue  # Filter out internal notifications
            
            wire_role = "tool" if msg.role == MessageRole.TOOL_RESULT else msg.role.value
            wire.append(LLMWireMessage(
                role=wire_role,
                content=msg.content,
                tool_calls=[tc.model_dump() for tc in msg.tool_calls] if msg.tool_calls else None,
                tool_call_id=msg.tool_call_id
            ))
        return wire
```

### 2.3 Tool Protocol & Execution Scheduler (`tools/engine.py`)

```python
class ToolExecutionContext(BaseModel):
    session_id: str
    turn_index: int
    workspace_root: Path
    permission_mode: str
    abort_event: asyncio.Event
    on_update: Optional[Callable[[str], Awaitable[None]]] = None

class ToolResult(BaseModel):
    output: str
    is_error: bool = False
    terminate: bool = False  # Hint to skip follow-up LLM calls
    details: Dict[str, Any] = Field(default_factory=dict)

class BaseTool(ABC):
    name: str
    description: str
    input_schema: Type[BaseModel]
    execution_mode: Literal["parallel", "sequential"] = "parallel"

    @abstractmethod
    async def execute(self, params: Any, context: ToolExecutionContext) -> ToolResult:
        pass

    def to_json_schema(self) -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.input_schema.model_json_schema()
            }
        }

class DynamicToolRegistry:
    """Manages two-tier tool loadout: Tier 1 Core Primitives vs Tier 2 Deferred/Lazy Suites."""
    
    TIER_1_CORE_NAMES = {"bash", "read", "write", "edit", "glob", "grep", "skill", "tool_search"}

    def __init__(self, catalog: Optional[ToolCatalog] = None):
        self.catalog = catalog or ToolCatalog()
        self._active_tools: Dict[str, BaseTool] = {}
        self._prior_declared_names: Set[str] = set()
        self._mount_tier_1()

    def _mount_tier_1(self) -> None:
        for name in self.TIER_1_CORE_NAMES:
            if tool := self.catalog.get(name):
                self._active_tools[name] = tool

    def mount_tools(self, names: List[str]) -> List[str]:
        mounted = []
        for name in names:
            if name not in self._active_tools and (tool := self.catalog.get(name)):
                self._active_tools[name] = tool
                mounted.append(name)
        return mounted

    def evict_tools(self, names: List[str]) -> List[str]:
        evicted = []
        for name in names:
            if name in self._active_tools and name not in self.TIER_1_CORE_NAMES:
                del self._active_tools[name]
                evicted.append(name)
        return evicted

    def get_declared_schemas(self) -> Tuple[bool, List[Dict[str, Any]]]:
        current_names = set(self._active_tools.keys())
        has_changed = current_names != self._prior_declared_names
        self._prior_declared_names = current_names
        return has_changed, [t.to_json_schema() for t in self._active_tools.values()]

    async def execute_batch(
        self,
        tool_calls: List[ToolCall],
        context: ToolExecutionContext
    ) -> List[Tuple[str, ToolResult]]:
        """Executes parallel tools concurrently and serializes sequential tools."""
        has_sequential = any(
            self._active_tools[tc.name].execution_mode == "sequential" 
            for tc in tool_calls if tc.name in self._active_tools
        )

        results: List[Tuple[str, ToolResult]] = []

        if has_sequential:
            # Sequential execution barrier
            for tc in tool_calls:
                res = await self._run_single_tool(tc, context)
                results.append((tc.id, res))
        else:
            # Concurrent parallel execution
            tasks = [self._run_single_tool(tc, context) for tc in tool_calls]
            executed = await asyncio.gather(*tasks)
            for tc, res in zip(tool_calls, executed):
                results.append((tc.id, res))

        return results

    async def _run_single_tool(self, tc: ToolCall, context: ToolExecutionContext) -> ToolResult:
        tool = self._active_tools.get(tc.name)
        if not tool:
            return ToolResult(output=f"Tool '{tc.name}' not found in active loadout. Use 'tool_search' to discover available tools.", is_error=True)
        try:
            # Deterministic JSON healing pre-pass
            args = tc.arguments
            if isinstance(args, str):
                args = JSONRepairEngine.repair(args)
            elif isinstance(args, dict):
                args = {k: (JSONRepairEngine.repair(v) if isinstance(v, str) and v.startswith(("{", "[")) else v) for k, v in args.items()}
                
            validated = tool.input_schema.model_validate(args)
            return await tool.execute(validated, context)
        except Exception as e:
            return ToolResult(output=f"Execution error: {str(e)}", is_error=True)

class ToolSearchInput(BaseModel):
    query: str = Field(description="Search term to find relevant deferred tools in the catalog")

class ToolSearchTool(BaseTool):
    """Meta-tool enabling the agent to search and lazily mount tools on demand."""
    name: str = "tool_search"
    description: str = "Search available tools in the external catalog and lazily mount them into the active tool schema."
    input_schema: Type[BaseModel] = ToolSearchInput

    def __init__(self, catalog: ToolCatalog, registry: DynamicToolRegistry):
        self.catalog = catalog
        self.registry = registry

    async def execute(self, params: ToolSearchInput, context: ToolExecutionContext) -> ToolResult:
        matches = self.catalog.search(params.query)
        if not matches:
            return ToolResult.success(f"No tools found matching query '{params.query}'.")
        
        mounted_names = self.registry.mount_tools([m.name for m in matches])
        descriptions = "\n".join([f"- {m.name}: {m.description}" for m in matches])
        return ToolResult.success(
            f"Found and mounted {len(mounted_names)} tools:\n{descriptions}\n"
            f"You may now call these tools in subsequent turns."
        )

class JSONRepairEngine:
    """Pre-processes and heals minor JSON syntax flaws emitted by LLMs."""
    
    @staticmethod
    def repair(raw_text: str) -> Any:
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
        except json.JSONDecodeError:
            open_braces = text.count("{") - text.count("}")
            open_brackets = text.count("[") - text.count("]")
            text = text + ("}" * max(0, open_braces)) + ("]" * max(0, open_brackets))
            return json.loads(text)
```

### 2.4 Pluggable Sandbox Backends (`sandbox/`)

```python
class BaseSandboxBackend(ABC):
    """Abstract interface for pluggable execution sandboxes."""
    
    @abstractmethod
    async def execute(
        self,
        command: str,
        timeout_ms: Optional[int] = None,
        abort_event: Optional[asyncio.Event] = None
    ) -> CommandResult: ...

class HostSubprocessSandbox(BaseSandboxBackend):
    """Local development sandbox with POSIX process group isolation."""
    
    def __init__(self, workspace_root: Path, default_timeout_ms: int = 30_000):
        self.workspace_root = workspace_root.resolve()
        self.default_timeout_ms = default_timeout_ms
        self.allowed_env = ["PATH", "HOME", "LANG", "TERM", "SHELL", "USER"]

    async def execute(
        self,
        command: str,
        timeout_ms: Optional[int] = None,
        abort_event: Optional[asyncio.Event] = None
    ) -> CommandResult:
        timeout_sec = (timeout_ms or self.default_timeout_ms) / 1000.0
        env = {k: os.environ[k] for k in self.allowed_env if k in os.environ}
        env["PWD"] = str(self.workspace_root)

        proc = await asyncio.create_subprocess_shell(
            command,
            cwd=str(self.workspace_root),
            env=env,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            preexec_fn=os.setsid  # Create new POSIX process group
        )

        try:
            communicate_task = asyncio.create_task(proc.communicate())
            if abort_event:
                abort_task = asyncio.create_task(abort_event.wait())
                done, pending = await asyncio.wait(
                    [communicate_task, abort_task],
                    timeout=timeout_sec,
                    return_when=asyncio.FIRST_COMPLETED
                )
                for p in pending:
                    p.cancel()
                if abort_task in done:
                    self._kill_process_group(proc.pid)
                    return CommandResult(exit_code=-1, output="Command aborted by user.", was_aborted=True)
            else:
                stdout_bytes, stderr_bytes = await asyncio.wait_for(communicate_task, timeout=timeout_sec)
        except asyncio.TimeoutError:
            self._kill_process_group(proc.pid)
            return CommandResult(exit_code=-1, output=f"Command timed out after {timeout_sec}s.", was_timeout=True)

        stdout_text = stdout_bytes.decode("utf-8", errors="replace")
        stderr_text = stderr_bytes.decode("utf-8", errors="replace")
        return CommandResult(
            exit_code=proc.returncode or 0,
            output=stdout_text + (f"\n[stderr]\n{stderr_text}" if stderr_text else "")
        )

    def _kill_process_group(self, pid: int) -> None:
        try:
            pgid = os.getpgid(pid)
            os.killpg(pgid, signal.SIGTERM)
            time.sleep(0.05)
            os.killpg(pgid, signal.SIGKILL)
        except ProcessLookupError:
            pass

class DockerContainerSandbox(BaseSandboxBackend):
    """Zero-trust ephemeral container sandbox for multi-tenant cloud execution."""
    
    def __init__(self, workspace_root: Path, image: str = "python:3.11-slim"):
        self.workspace_root = workspace_root.resolve()
        self.image = image
        self.container_id: Optional[str] = None

    async def execute(
        self,
        command: str,
        timeout_ms: Optional[int] = None,
        abort_event: Optional[asyncio.Event] = None
    ) -> CommandResult:
        # Executes `docker exec` against the ephemeral container with resource caps
        ...
```

### 2.5 Security & Governance Gate (`permissions/checker.py`)

```python
class PermissionMode(str, Enum):
    DEFAULT = "default"  # Prompts for interactive confirmation on write/execute
    AUTO = "auto"        # Fully automated execution within sandbox bounds
    PLAN = "plan"        # Read-only planning mode (blocks all mutative operations)

class PermissionChecker:
    """Enforces strict path boundaries, command deny rules, and permission modes."""
    
    def __init__(self, mode: PermissionMode, workspace_root: Path):
        self.mode = mode
        self.workspace_root = workspace_root.resolve()
        self.denied_path_patterns = ["**/.env*", "**/id_rsa*", "**/*.pem", "/etc/**", "/var/**"]
        self.denied_commands = [
            re.compile(r"\brm\s+-rf\s+/", re.IGNORECASE),
            re.compile(r"\bmkfs\b", re.IGNORECASE),
            re.compile(r"\bdd\s+if=", re.IGNORECASE),
            re.compile(r"\bDROP\s+DATABASE\b", re.IGNORECASE),
            re.compile(r":\(\)\s*\{\s*:\|:&\s*\};:", re.IGNORECASE),
        ]

    def check(self, tool_name: str, params: Dict[str, Any]) -> PermissionDecision:
        # 1. Plan Mode Gate
        if self.mode == PermissionMode.PLAN and tool_name in ["write", "edit", "bash", "git_commit"]:
            return PermissionDecision(allowed=False, reason="Plan mode is read-only. Mutating operations are forbidden.")

        # 2. Path Traversal & Sensitive File Inspection
        if "file_path" in params:
            target_path = (self.workspace_root / params["file_path"]).resolve()
            if not str(target_path).startswith(str(self.workspace_root)):
                return PermissionDecision(allowed=False, reason="Path escapes workspace boundary (directory traversal blocked).")
            for pattern in self.denied_path_patterns:
                if fnmatch.fnmatch(str(target_path), pattern):
                    return PermissionDecision(allowed=False, reason=f"Access to '{pattern}' is forbidden by security policy.")

        # 3. Command Deny Regex
        if tool_name == "bash" and "command" in params:
            for regex in self.denied_commands:
                if regex.search(params["command"]):
                    return PermissionDecision(allowed=False, reason="Command matches destructive blacklisted pattern.")

        return PermissionDecision(allowed=True)
```

### 2.6 Sub-Agent Spawner with Context Isolation (`subagents/coordinator.py`)

```python
class SubagentCoordinator:
    """Spawns child sub-agents with clean, isolated context windows (DeepAgents pattern)."""
    
    def __init__(self, parent_agent_factory: Callable[..., Any]):
        self.parent_agent_factory = parent_agent_factory

    async def run_subagent(
        self,
        prompt: str,
        scoped_tools: List[str],
        timeout_sec: float = 120.0
    ) -> str:
        """Spawns a child agent, runs it to completion, and returns only the final summary."""
        child_agent = self.parent_agent_factory(scoped_tools=scoped_tools)
        
        # Child iterates in its own isolated context
        final_response = ""
        async for event in child_agent.prompt(prompt):
            if event.type == "message_end" and event.role == "assistant":
                final_response = event.content
            elif event.type == "agent_end":
                break

        return final_response
```

### 2.7 Event-Sourced SessionStore (`engine/session_store.py`)

```python
class SessionStore:
    """Appends immutable JSONL events to disk for durable disaster recovery and resumption."""
    
    def __init__(self, storage_dir: Path = Path("~/.agent-harness/sessions").expanduser()):
        self.storage_dir = storage_dir
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def append_event(self, session_id: str, event_type: str, payload: Dict[str, Any]) -> None:
        log_file = self.storage_dir / f"{session_id}.jsonl"
        record = {
            "session_id": session_id,
            "type": event_type,
            "timestamp": time.time(),
            "payload": payload
        }
        with log_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, default=str) + "\n")

    def load_transcript(self, session_id: str) -> List[AgentMessage]:
        log_file = self.storage_dir / f"{session_id}.jsonl"
        if not log_file.exists():
            raise FileNotFoundError(f"Session '{session_id}' not found.")
            
        messages: List[AgentMessage] = []
        with log_file.open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                record = json.loads(line)
                if record.get("type") == "message_end":
                    messages.append(AgentMessage(**record["payload"]))
        return messages
```

### 2.8 SqliteSessionBackend with Message DAG Branching (`engine/sqlite_session.py`)

```python
class SqliteSessionBackend:
    """ACID-compliant SQLite session backend supporting branch DAGs, forking, and WAL snapshots."""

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

    def get_branch_history(self, branch_id: str) -> List[AgentMessage]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT payload FROM turns WHERE branch_id = ? ORDER BY turn_index ASC", (branch_id,))
            rows = cursor.fetchall()
            return [AgentMessage(**json.loads(row[0])) for row in rows]
```

### 2.9 Auto-Delta Context Compiler (`context/auto_delta.py`)

```python
class AutoDeltaContextCompiler:
    """Manages SHA-256 slice fingerprints and enforces Must vs Should budget partitioning."""

    def __init__(self, token_limit: int = 100_000):
        self.token_limit = token_limit
        self.injected_hashes: Dict[str, str] = {}

    def compile(
        self,
        must_sources: Dict[str, str],
        should_sources: Dict[str, str],
        force_full: bool = False
    ) -> Tuple[str, List[str]]:
        emitted_parts: List[str] = []
        omitted_sources: List[str] = []

        # 1. Must channels (Always retained)
        for name, text in must_sources.items():
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
            if not force_full and self.injected_hashes.get(name) == digest:
                omitted_sources.append(name)
                continue
            self.injected_hashes[name] = digest
            emitted_parts.append(text)

        # 2. Should channels (Elastic trimming on budget overflow)
        allocated_tokens = sum(len(p) // 4 for p in emitted_parts)
        for name, text in should_sources.items():
            est_tokens = len(text) // 4
            if allocated_tokens + est_tokens > self.token_limit:
                omitted_sources.append(f"{name} [dropped: budget overrun]")
                continue
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
            if not force_full and self.injected_hashes.get(name) == digest:
                omitted_sources.append(name)
                continue
            self.injected_hashes[name] = digest
            emitted_parts.append(text)
            allocated_tokens += est_tokens

        return "\n\n".join(emitted_parts), omitted_sources
```

### 2.10 Paired Comparative Evaluation Runner (`evals/runner.py`)

```python
class EvalCase(BaseModel):
    id: str
    prompt: str
    expected_files: Dict[str, str]
    verify_command: Optional[str] = None

class PairedEvalRunner:
    """Orchestrates paired A/B comparative benchmarks across identical cohorts."""

    def __init__(self, cases: List[EvalCase], repetitions: int = 3):
        self.cases = cases
        self.repetitions = repetitions

    async def run_cohort(
        self,
        control_factory: Callable[[], Any],
        treatment_factory: Callable[[], Any]
    ) -> Dict[str, Any]:
        results = []
        for case in self.cases:
            for rep in range(self.repetitions):
                # Alternate execution order to eliminate order/cache bias
                order = [("control", control_factory), ("treatment", treatment_factory)]
                if rep % 2 == 1:
                    order.reverse()

                arm_scores = {}
                for arm_name, factory in order:
                    agent = factory()
                    score = await self._run_single_arm(agent, case)
                    arm_scores[arm_name] = score

                results.append({"case_id": case.id, "rep": rep, "scores": arm_scores})

        return self._compute_lift(results)

    async def _run_single_arm(self, agent: Any, case: EvalCase) -> bool:
        # Run agent in isolated environment and verify with deterministic judge
        ...

    def _compute_lift(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        # Computes pass rate lift, token deltas, and marks blocked pairs
        ...
```

### 2.11 Structured UX & Tool Result Pruner (`compaction/pruner.py`)

```python
class ToolResultPruner:
    """Replaces older bulky tool outputs with concise cryptographic summaries to reclaim token space."""

    def __init__(self, keep_recent_turns: int = 4):
        self.keep_recent_turns = keep_recent_turns

    def prune_transcript(self, messages: List[AgentMessage], current_turn: int) -> List[AgentMessage]:
        pruned_messages: List[AgentMessage] = []
        for msg in messages:
            if msg.role == MessageRole.TOOL_RESULT and (current_turn - msg.turn_index) > self.keep_recent_turns:
                # If tool output exceeds 500 chars, replace with compact summary
                if len(msg.content) > 500:
                    digest = hashlib.sha256(msg.content.encode("utf-8")).hexdigest()[:8]
                    compact_content = (
                        f"[Historical Tool Result Pruned (turn {msg.turn_index}): "
                        f"Original length {len(msg.content)} chars; SHA256: {digest}]. "
                        f"Logical deductions and subsequent actions remain intact."
                    )
                    pruned_messages.append(msg.model_copy(update={"content": compact_content}))
                    continue
            pruned_messages.append(msg)
        return pruned_messages
```

---

## 3. End-to-End Sequence Diagrams

### 3.1 Four-Stage Lifecycle Hook Execution Flow

```mermaid
sequenceDiagram
    autonumber
    actor Caller as Caller
    participant Agent as Agent Coroutine Loop
    participant CtxMgr as Context & Offload Manager
    participant Hooks as Lifecycle Hooks
    participant LLM as BaseLLMProvider
    participant Perm as Permission Gate
    participant Tool as Tool Engine & Sandbox

    Caller->>Agent: prompt(user_input)
    Agent-->>Caller: event: agent_start

    loop Turn Execution (turns < max_turns)
        Agent-->>Caller: event: turn_start

        Agent->>CtxMgr: transformContext(messages)
        CtxMgr-->>Agent: pruned_messages

        Agent->>Hooks: prepareRequest(pruned_messages)
        Hooks-->>Agent: canonical_messages

        Agent->>CtxMgr: convert_to_llm(canonical_messages)
        CtxMgr-->>Agent: wire_messages

        Agent->>LLM: stream(wire_messages, tools)
        loop Token Streaming
            LLM-->>Agent: Token Delta
            Agent-->>Caller: event: token (delta)
        end
        LLM-->>Agent: ToolCall(name, args)
        Agent-->>Caller: event: message_end

        Agent->>Hooks: beforeToolCall(tool_call)
        Agent->>Perm: check(tool_name, args)

        alt Allowed
            Agent-->>Caller: event: tool_start
            Agent->>Tool: execute(args, context)
            Tool-->>Agent: ToolResult(raw_output)
            
            Agent->>CtxMgr: offload_large_output(raw_output)
            CtxMgr-->>Agent: safe_output (truncated/disk-offloaded)
            
            Agent->>Hooks: afterToolCall(safe_output)
            Agent-->>Caller: event: tool_end
        else Denied
            Perm-->>Agent: Denied (Reason)
            Agent-->>Caller: event: tool_end(error=Reason)
        end

        Agent->>Hooks: finishTurn(turn_state)
        Hooks-->>Agent: Decision: continue | end | default
        Agent-->>Caller: event: turn_end

        opt Decision == 'end' or stop_reason == 'stop'
            break
        end
    end

    Agent-->>Caller: event: agent_end
```

### 3.2 Sub-Agent Task Delegation with Isolated Context

```mermaid
sequenceDiagram
    autonumber
    actor User as User
    participant Parent as Parent Agent Loop
    participant SubCoord as Subagent Coordinator
    participant Child as Isolated Child Agent (New Context)
    participant FS as Filesystem / Tools

    User->>Parent: "Analyze the 50 log files and summarize error spikes"
    Parent->>SubCoord: subagent(prompt="Scan all logs in /var/logs", tools=["glob", "grep"])
    
    Note over Child: Child starts with clean context (0 tokens)
    SubCoord->>Child: prompt("Scan all logs in /var/logs")
    
    loop Child Independent Exploration (10 turns)
        Child->>FS: glob("*.log")
        FS-->>Child: 50 file paths
        Child->>FS: grep("ERROR|FATAL")
        FS-->>Child: 200 matches (15,000 tokens of intermediate logs)
        Child->>Child: Synthesize Error Summary
    end

    Child-->>SubCoord: Final Report: "3 error spikes found in auth.log between 02:00-02:15"
    SubCoord-->>Parent: ToolResult: "3 error spikes found in auth.log between 02:00-02:15"
    
    Note over Parent: Parent context receives ONLY 30 tokens instead of 15,000!
    Parent-->>User: "Here is the summary of the log analysis..."
```

---

## 4. State Machines

### 4.1 Master Agent State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle: Init
    Idle --> Running: prompt() received
    
    Running --> TransformingContext: transformContext()
    TransformingContext --> PreparingRequest: prepareRequest()
    PreparingRequest --> StreamingModel: Dispatch wire transcript
    
    StreamingModel --> ExecutingTools: ToolCall received
    StreamingModel --> TurnSettled: Stop Reason = stop
    StreamingModel --> Aborted: abort() signaled
    
    ExecutingTools --> PreflightBarrier: beforeToolCall() & PermCheck
    PreflightBarrier --> ToolRunning: Allowed
    PreflightBarrier --> ToolBlocked: Denied / Terminate
    
    ToolRunning --> OffloadingOutput: Raw output produced
    OffloadingOutput --> PostflightHook: afterToolCall()
    PostflightHook --> TurnSettled: Tool Result recorded
    
    TurnSettled --> CheckingQueues: finishTurn() & Poll Steering
    CheckingQueues --> Running: Continue turn (followUp / toolResult)
    CheckingQueues --> Completed: No pending queues
    
    Completed --> Idle: Emit agent_end(completed)
    Aborted --> Idle: Emit agent_end(cancelled)
```

---

## 5. Security & Isolation Matrix

| Threat Vector | Attack Mechanism | Harness Architectural Mitigation |
| :--- | :--- | :--- |
| **Directory Traversal** | `../../../../etc/shadow` via `read` or `write` | Canonicalization via `os.path.realpath()`; target path must strictly start with `workspace_root`. |
| **Fork Bomb** | `:(){ :|:& };:` in `bash` tool | Regex command deny scanner + POSIX session group termination (`os.killpg`). |
| **Zombie Background Runaways** | Background child processes spawned by shell scripts | `preexec_fn=os.setsid` establishes process group. On timeout or abort, `SIGKILL` sent to `-PID`. |
| **Context Exhaustion Flooding** | Massive `cat` or `grep` output (e.g. 500,000 chars) | `ContextManager.offload_large_output()` spools data to disk and injects tail pointer ($<1,500$ chars). |
| **Host Secret Exfiltration** | Reading host `os.environ` via `env` or `echo $OPENAI_API_KEY` | Environment variable whitelist scrubbing before subprocess spawn (`allowed_env`). |

---
*(End of Universal Base Agent Harness System Design Document — SDD v1.0.0)*
