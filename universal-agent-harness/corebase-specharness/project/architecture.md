# Architecture

> Ownership: `Adopter-owned`  
> Status: `Approved v1.0.0` (Sourced from `docs/SYSTEM_ARCHITECTURE.md` and `docs/SYSTEM_DESIGN.md`)

## System Snapshot

- Repository type: Modular In-Process Autonomous Agent Execution SDK (`agent-harness`).
- Primary runtime(s): Python 3.11+ (asyncio coroutines).
- Main entrypoints: `Agent.prompt()`, `Agent.steer()`, `Agent.abort()`, CLI REPL (`agent-harness`).
- Deployment shape: In-process library embedding; optional standalone Docker sandbox; zero background daemons.
- Confidence: `High`

## Top-Level Components

| Component | Responsibility | Key Paths | Notes |
| - | - | - | - |
| **Engine** | Central while-loop, dual-message DAG, in-flight steering, abort, interactive approval | `src/agent_harness/engine/` | Sub-millisecond loop latency SLA |
| **Context** | Tool output disk offloader, SHA-256 session auto-delta, Must/Should partitioning | `src/agent_harness/context/` | Cuts context duplication 40–60% |
| **Tools** | BaseTool Pydantic v2 contract, two-tier dynamic registry, JSON repair engine | `src/agent_harness/tools/` | Starts with 8 primitives; dynamic deferred loadout |
| **Sandbox** | POSIX process group sandboxing (`os.setsid`), kill SLA (<50ms), secret scrubber | `src/agent_harness/sandbox/` | OS-level boundary, not prompt-level |
| **Filesystem** | Atomic swap writes, unique-match code edits, line-paginated reads, ripgrep crawler | `src/agent_harness/filesystem/` | Safe editing without full-file hallucination |
| **Git** | Status inspector, unified diffs, conventional committer, branch manager | `src/agent_harness/git/` | Version control automation |
| **Permissions** | 3 modes (`DEFAULT`, `AUTO`, `PLAN`), path canonicalization, command blocklist | `src/agent_harness/permissions/` | Traversal prevention & async approval broker |
| **Hooks** | Four-stage interceptors (`prepare_request`, `before_tool_call`, `after_tool_call`, `finish_turn`) | `src/agent_harness/hooks/` | Lifecycle extensibility & early turn termination |
| **Subagents** | Context-isolated child agent spawner & summary synthesizer | `src/agent_harness/subagents/` | Prevents parent context pollution |
| **Skills** | Anthropic-compatible `SKILL.md` parser, discovery, frontmatter tool bundler | `src/agent_harness/skills/` | On-demand knowledge & dynamic tool unlocking |
| **MCP** | Model Context Protocol client over `stdio` and `sse` transports | `src/agent_harness/mcp/` | Universal external tool interoperability |
| **Providers** | Model abstraction, wire protocol adapters, prompt-cache alignment, Mock provider | `src/agent_harness/providers/` | Static-Head / Dynamic-Tail prompt caching |
| **Compaction** | Sliding-window summarizer & historical tool result pruner (>4 turns) | `src/agent_harness/compaction/` | Cryptographic 1-line pointers save 70% tokens |
| **UX Gates** | DeepSeek Harness UX gates (`ask_user_question`, `present`, `todo_write`) | `src/agent_harness/ux/` | Deterministic HITL clarification & deliverables |
| **Evals** | Paired comparative A/B cohort runner, alternating arms, deterministic judges | `src/agent_harness/evals/` | Objective lift $\Delta$ calculation |

## Runtime Boundaries

- **Tool Execution Boundary**:
  - Owner: `HostSubprocessSandbox` / `DockerContainerSandbox`
  - Crossing rule: Commands run in dedicated POSIX process groups (`preexec_fn=os.setsid`) with environment variables scrubbed of API keys. Runaways killed via `os.killpg(SIGKILL)`.
- **Filesystem Boundary**:
  - Owner: `PermissionChecker` & `PathRuleValidator`
  - Crossing rule: Mandatory canonicalization via `os.path.realpath()`. Target files must start with `workspace_root`. Symlink and path traversal attacks (`../../etc/passwd`) fail closed.
- **Context Boundary**:
  - Owner: `ContextManager` & `DiskOutputOffloader`
  - Crossing rule: Tool outputs exceeding 10,000 characters are spooled to `/tmp/agent_outputs/` and replaced with $<1,500$ character tail preview + pointer.

## Safe Change Guidance

- High-risk areas: Process group signal termination, path canonicalization, approval broker future resolution, prompt-cache breakpoint alignment.
- Required proof: 100% offline deterministic test suite passing via `MockLLMProvider` ($0 API token cost).

## Architectural Decision Records (ADRs)

19 formal ADRs are documented and maintained under `docs/adr/`:
- Complete ledger: `docs/adr/index.md`.
