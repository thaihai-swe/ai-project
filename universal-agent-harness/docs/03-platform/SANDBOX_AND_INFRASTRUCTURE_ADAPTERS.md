# Sandbox and Infrastructure Adapters

**Document ID:** DOC-012  
**Version:** 0.1.0  
**Status:** Draft for review — not approved  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Separation of concerns

A `ProcessExecutor` supplies spawn, stdout/stderr, timeout, signal and cleanup; it is **not** a sandbox. A `SandboxBackend` enforces isolation of filesystem, network, process capabilities, credentials and resources. Never present `os.setsid` as a security boundary.

## 2. Execution adapter contract

```python
class ExecutionBackend(Protocol):
    async def execute(self, spec: "ExecutionSpec", context: "ExecutionContext") -> "ExecutionResult": ...
    async def terminate(self, execution_id: str) -> None: ...
    async def reconcile(self, execution_id: str) -> "ExecutionStatus": ...
```
`ExecutionSpec` contains mounts, network egress policy, user IDs, CPU/RAM/PID limits, timeout, working directory and allowed environment; required restrictions must fail closed if unsupported.

## 3. Host and container implementations

Host process groups are permissible only for trusted local development. Production untrusted code uses appropriately configured rootless/isolated container or stronger environment. Rootless Docker alone is not proof of complete isolation; verify seccomp/capabilities, mount scope, writable paths, egress and escape threats.

## 4. Provider and storage adapters

LLM adapters provide capability discovery, streaming normalization, backoff and accounting. Persistence adapters implement schema migrations, atomic event append and lease/checkpoint semantics. Object storage adapters provide scoped references and retention. MCP transport adapters support stdio and current Streamable HTTP where applicable; SSE support is a compatibility option.

## 5. Platform support

POSIX-specific subprocess semantics are optional. Core imports MUST succeed on other supported OSes even if individual executors are unavailable. Document support matrices for Linux/macOS/Windows and cloud runners.

## 6. Validation

Test unavailable isolation feature -> refusal; cancelled process group, dangling child cleanup, filesystem/network denial, crash and reconcile, provider disconnect, wrong credential scope, adapter concurrency and configuration drift.

## Source lineage and claim classification

- **Legacy source-derived:** The three files in `docs/legacy/` document the original pure-Python coroutine loop, provider separation, tool contracts, permissions, context pruning, persistence and planned domain applications. They remain preserved verbatim.
- **Proposed redesign:** Three-layer/three-package boundaries, refined durable execution, tenant-aware policy, provenance and capability composition are architectural recommendations pending explicit approval.
- **Not verified:** Repository source, test output, referenced prior implementation plan and the nineteen ADR files were not supplied. Statements about production readiness, actual completed features and performance are not independently validated.
- **External inspiration:** Pi's small agent core and Google Research Harness²'s evaluation/improvement ideas inform the direction, but exact third-party feature compatibility is not asserted here.

## Consolidation addendum — isolation classes (v0.8.0)
`HostProcessExecutor` offers lifecycle control, not a zero-trust sandbox; process groups and env scrubbing do not restrict filesystem or network access. `IsolatedSandbox` implementations must explicitly report filesystem mounts, network egress, UID/capabilities, CPU/memory/PID limits, secrets ingress, artifact export and cleanup guarantees. Untrusted shell/code requires a defensible isolation environment (hardened container or stronger). Runtime rejects a tool if its declared minimum isolation level exceeds available backend capabilities. SQLite WAL supports a constrained single-host deployment profile, not distributed fencing by itself.
**Negative tests:** child process escape, symlink TOCTOU, network exfiltration, container mount escape, stale worker writes, interrupted cleanup.
