# Project Tech Stack

> Note: Sourced from `docs/UNIVERSAL_AGENT_HARNESS_PRD.md`, `docs/SYSTEM_ARCHITECTURE.md`, and `docs/SYSTEM_DESIGN.md`.

## Languages & Runtimes

| Language | Version | Purpose | Package Manager |
| - | - | - | - |
| Python | 3.11+ | Core SDK, in-process coroutine loop, sandboxing, and provider adapters | `uv` |

## Frameworks

| Framework | Version | Purpose | Docs |
| - | - | - | - |
| Pure Python `asyncio` | 3.11+ stdlib | Event-driven agent coroutine while-loop without external framework bloat | [Python asyncio](https://docs.python.org/3/library/asyncio.html) |

## Key Dependencies

| Package | Version | Purpose | Notes |
| - | - | - | - |
| `pydantic` | `>=2.0.0` | Strict tool parameter validation & automated JSON Schema generation | Zero bloat, fast serialization |
| `pytest` | `>=8.0.0` (dev) | Deterministic unit and integration test runner | $0 offline testing via `MockLLMProvider` |
| `pytest-asyncio` | `>=0.23.0` (dev) | Async coroutine fixture & event loop management | Testing streaming event generators |
| `httpx` | `>=0.27.0` (optional) | Asynchronous HTTP client for cloud LLM providers | OpenAI, Anthropic, Ollama streams |
| `rich` | `>=13.7.0` (optional) | Terminal syntax highlighting, spinners, and REPL | CLI developer interface |

## Internal Libraries & Utilities

| Module | Path | Purpose | Key Exports |
| - | - | - | - |
| `engine` | `src/agent_harness/engine/` | Central loop, dual-message DAG, steering, abort signal, approval broker | `Agent`, `AgentMessage`, `LLMWireMessage`, `ApprovalBroker` |
| `context` | `src/agent_harness/context/` | Output disk offloader, SHA-256 session auto-delta, Must/Should budget | `ContextManager`, `DiskOutputOffloader`, `AutoDeltaCompiler` |
| `tools` | `src/agent_harness/tools/` | BaseTool contract, dynamic registry, catalog, JSON repair | `BaseTool`, `DynamicToolRegistry`, `ToolCatalog`, `JSONRepairEngine` |
| `sandbox` | `src/agent_harness/sandbox/` | Host POSIX process group sandbox (`os.setsid`) & Docker container | `HostSubprocessSandbox`, `DockerContainerSandbox` |
| `filesystem` | `src/agent_harness/filesystem/` | Atomic file operations (read, write, edit, glob, grep) | `ReadTool`, `WriteTool`, `EditTool`, `GlobTool`, `GrepTool` |
| `git` | `src/agent_harness/git/` | Version control automation | `GitStatusTool`, `GitDiffTool`, `GitCommitTool`, `GitBranchTool` |
| `permissions` | `src/agent_harness/permissions/` | Multi-mode governance (`DEFAULT`, `AUTO`, `PLAN`), path rules | `PermissionChecker`, `PermissionMode` |
| `hooks` | `src/agent_harness/hooks/` | Four-stage lifecycle hooks (prepare, before, after, finish) | `AgentHooks`, `HookDecision` |
| `skills` | `src/agent_harness/skills/` | Dynamic Anthropic-compatible `SKILL.md` parser & tool bundler | `SkillLoader`, `SkillTool` |
| `mcp` | `src/agent_harness/mcp/` | Model Context Protocol client (`stdio` and `sse`) | `MCPClient` |
| `providers` | `src/agent_harness/providers/` | Unified LLM abstraction, prompt cache aligner, mock fixture | `BaseLLMProvider`, `MockLLMProvider`, wire adapters |
| `evals` | `src/agent_harness/evals/` | Paired comparative A/B behavioral evaluation harness | `PairedEvalRunner`, deterministic judges |
| `compaction`| `src/agent_harness/compaction/` | Historical tool result pruner (>4 turns) | `ToolResultPruner` |
| `ux` | `src/agent_harness/ux/` | DeepSeek Harness UX gates | `AskUserQuestionTool`, `PresentTool`, `TodoWriteTool` |

## External APIs

| API | Base URL | Auth | Rate Limit | SDK |
| - | - | - | - | - |
| Anthropic Messages API | `https://api.anthropic.com` | Bearer Header | Provider tier | Direct HTTP streaming via `httpx` |
| OpenAI Chat Completions | `https://api.openai.com` | Bearer Header | Provider tier | Direct HTTP streaming via `httpx` |
| Ollama Local API | `http://localhost:11434` | None / Local | Hardware bound | Direct HTTP streaming via `httpx` |

## Databases & Storage

| Store | Type | Purpose | Access Pattern |
| - | - | - | - |
| SQLite WAL | Relational Embedded | Message DAG branching, snapshot forking, session recovery | `sqlite3` stdlib with `PRAGMA journal_mode=WAL` |
| JSONL Session Logs | Flat file append-only | Streaming audit logging & lightweight crash replay | `~/.agent-harness/sessions/<id>.jsonl` |
| Tool Output Spool | Flat file | Raw outputs exceeding 10,000 characters | `/tmp/agent_outputs/output_<id>.txt` |

## Development Tools

| Tool | Purpose | Config File | Key Commands |
| - | - | - | - |
| `pytest` | Unit & integration testing | `pyproject.toml` | `uv run --extra dev pytest tests/ -v` |
| `ruff` | Linting and code formatting | `pyproject.toml` | `uv run --extra dev ruff check .`, `uv run --extra dev ruff format .` |
| `mypy` | Static type checking | `pyproject.toml` | `uv run --extra dev mypy src/ --strict` |
| `git` | Version control & branch management | `.gitignore` | `git status`, `git commit` |

## Environment Variables

| Variable | Purpose | Required | Default |
| - | - | - | - |
| `OPENAI_API_KEY` | OpenAI provider authentication | No (only if using OpenAI) | None |
| `ANTHROPIC_API_KEY` | Anthropic provider authentication | No (only if using Anthropic) | None |
| `OLLAMA_HOST` | Ollama service endpoint | No (only if using local models) | `http://localhost:11434` |
| `AGENT_HARNESS_DATA_DIR` | Session and memory root path | No | `~/.agent-harness/` |

## Version Pinning Policy

- Production deps: Strict lower bounds (`pydantic>=2.0.0`).
- Dev deps: Pinned in `pyproject.toml`.
- Upgrade cadence: Monthly review.
- Security patches: Applied within 48h.
