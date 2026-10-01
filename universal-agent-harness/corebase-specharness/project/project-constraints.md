# Project Constraints

> Ownership: `Adopter-owned`  
> Reference: `docs/UNIVERSAL_AGENT_HARNESS_PRD.md` Section 5 (Performance SLAs)

## Performance Budgets

| Metric | Budget | Measurement | Enforcement |
| - | - | - | - |
| Loop Latency Overhead | $< 5.0\text{ ms}$ per turn | Benchmark coroutine while-loop time excluding LLM | Automated benchmark in CI |
| Subprocess Termination SLA | $< 50\text{ ms}$ | Time between timeout/abort and `os.killpg(SIGKILL)` | Process group kill benchmark |
| Memory Footprint | $< 100\text{ MB}$ RSS | Base SDK in-process memory | CI memory profiling |
| Dynamic Tool Token Reduction | $\ge 80\%$ on turn 1 | Input token count vs static 40-tool injection | Eval benchmark |
| Prompt Cache Hit Rate | $\ge 99\%$ consecutive | Anthropic / DeepSeek prompt cache metrics | Wire adapter test assertions |
| Offline CI Spend | Exactly $0 | Unit & integration tests run via `MockLLMProvider` | No API keys required in CI |

## Compliance Requirements

- **Auditability**: All tool executions and raw model outputs must be recorded in append-only JSONL event logs or SQLite WAL tables.
- **Zero Token Leakage**: Sensitive credentials (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, etc.) must be scrubbed from subprocess environments.
- **Offline Determinism**: No network calls to third-party LLMs or remote APIs during test execution.

## Operational Constraints

- **Process Isolation**: Every host subprocess must be launched within its own POSIX process group (`preexec_fn=os.setsid`) to guarantee clean termination (`os.killpg(SIGKILL)`).
- **Non-Blocking Governance**: Human-in-the-loop approvals in `DEFAULT` mode must be managed via non-blocking asynchronous futures (`ApprovalBroker`) without blocking Python event loop execution.
- **Disk Offloading**: Any single tool stdout/stderr exceeding 10,000 characters must be spooled to disk, injecting only a 1,500-character tail preview.

## Security Requirements

- Authentication model: Bearer API keys passed via direct provider constructor or scrubbed environment.
- Authorization model: 3 permission modes (`DEFAULT` interactive approval, `AUTO` automated workspace, `PLAN` strictly read-only).
- Secret management: Host environment scrubbed of `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `AWS_SECRET_ACCESS_KEY` before subprocess execution.
- Path safety: Mandatory `os.path.realpath()` asserting containment within `workspace_root`. Blocked patterns: `.env*`, `id_rsa*`, `.pem`.
- Command blocklist: Regex denial for catastrophic shell patterns (`rm -rf /`, `mkfs`, fork bombs).

## Technology Constraints

### Approved

| Category | Approved Options |
| - | - |
| Languages | Python 3.11+ |
| Frameworks | Python standard library `asyncio` |
| Serialization & Typing | Pydantic v2 |
| Testing | `pytest`, `pytest-asyncio`, `MockLLMProvider` |
| Storage | Embedded SQLite with WAL mode, JSONL flat files |
| Code Organisation | SOLID single-class-per-file modular architecture (at most 1 class per `.py` file) |

### Forbidden

| Technology | Reason |
| - | - |
| Heavy Orchestration Frameworks (LangChain, AutoGen, CrewAI, LlamaIndex, Semantic Kernel, DSPy) | Violates Zero Framework Bloat principle; multi-layer inheritance obscures trace and streaming; strictly forbidden |
| Vector DB Servers (Pinecone, Milvus, Qdrant) | SDK must be zero-daemon and lightweight in-process |
| Prompt-only Security Guards | Security must be enforced at the OS / filesystem boundary, not by hoping the LLM will follow instructions |
