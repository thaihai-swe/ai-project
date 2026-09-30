# ADR 0012: Pluggable Sandbox Backends (Host Subprocess vs Docker Container)

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect, Security  
**Scope:** Universal Base Agent Harness  
**References:** Docker SDK for Python, gVisor Runsc, `langchain-ai/deepagents`

---

## 1. Context and Problem Statement
Different deployment environments have mutually exclusive sandboxing requirements:
* **Local Development & CI/CD Runners**: Developers require sub-millisecond command startup latency and direct access to local development binaries (node, python, git). Spawning heavy containers for every simple `git status` or `ls` creates unacceptable local latency.
* **Production Enterprise Cloud**: When agents run on shared multi-tenant cloud servers or execute untrusted third-party code, running commands directly on the host operating system is a catastrophic security vulnerability, regardless of regex pattern filtering.

## 2. Decision
We implement a **Pluggable Sandbox Backend Interface** (`BaseSandboxBackend`):

```python
class BaseSandboxBackend(ABC):
    @abstractmethod
    async def execute(self, command: str, timeout_sec: float, abort_event: Optional[asyncio.Event] = None) -> CommandResult: ...
    @abstractmethod
    async def copy_in(self, local_src: Path, remote_dst: str) -> None: ...
    @abstractmethod
    async def copy_out(self, remote_src: str, local_dst: Path) -> None: ...
```

### Supported Implementations:
1. **`HostSubprocessSandbox` (Local/Dev Default)**:
   - Spawns subprocesses on the host using `preexec_fn=os.setsid`.
   - Environment variables are scrubbed of secrets.
   - Enforces 30s timeouts and recursive process group termination via `os.killpg(SIGKILL)`.
2. **`DockerContainerSandbox` (Zero-Trust Cloud Production)**:
   - Spawns an ephemeral Docker container (e.g. `python:3.11-slim` or custom runtime image).
   - Enforces hardware resource caps: `--cpus=2.0`, `--memory=2g`, `--pids-limit=100`.
   - Mounts the target workspace directory with restricted capabilities (`--cap-drop=ALL`).
   - Automatically destroys the container when the agent session concludes.

## 3. Consequences

### Positive:
* Developers experience 0ms container startup overhead during local prototyping.
* Enterprise deployments achieve true multi-tenant virtualization and kernel isolation.
* Downstream agents (Coding Agent, RAG platform) switch between host and container execution with a single configuration flag (`sandbox_backend = "docker"`).
