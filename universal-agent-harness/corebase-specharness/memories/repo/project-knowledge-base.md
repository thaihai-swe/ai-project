# Project Knowledge Base

Durable descriptive knowledge for this repository. Managed via `/starter-init` and `/context-memory`.

## Preserved Behavior Baseline

- **Zero Bloat Principle**: Must never introduce heavyweight orchestration frameworks (LangChain, AutoGen, CrewAI). All coroutine orchestration must remain in pure Python 3.11+ standard library asyncio.
- **Tool-Level Fencing**: Security boundaries must be enforced at the OS level (`os.setsid`, `os.killpg(SIGKILL)`, `os.path.realpath`), never by relying on LLM system prompt obedience.
- **$0-Cost Offline TDD**: 100% of unit and integration test suites must pass offline using `MockLLMProvider` without making external network calls or requiring API keys.

## Operational Watchouts & Gotchas

- **Subprocess Session Termination**: Must always use `preexec_fn=os.setsid` on POSIX systems so runaway process trees can be killed with `os.killpg(pgid, signal.SIGKILL)`.
- **Approval Broker Async**: Must resolve approvals using `asyncio.Future` to ensure interactive human governance does not block web server event loops.
- **Tool Output Flooding**: Tool results exceeding 10,000 characters must be spooled to disk to prevent context window exhaustion.
- **Cross-Mount File Replacement**: Creating temporary swap files in `/tmp` fails with `EXDEV` when the target is on another volume; always anchor swap files in `path.parent`.
- **Path Confinement Security**: Path resolution must resolve symlinks with `os.path.realpath` before testing `is_relative_to(workspace_root)` to prevent symlink traversal attacks.

## System Pointers

- Architecture & Components: See `corebase-specharness/project/architecture.md` and `docs/SYSTEM_ARCHITECTURE.md`.
- Tech Stack & Dependencies: See `corebase-specharness/project/tech-stack.md`.
- Project Constraints & Compliance: See `corebase-specharness/project/project-constraints.md`.
- Domain Vocabulary: See `corebase-specharness/project/glossary.md`.
- Normative Policies: See `corebase-specharness/memories/repo/core-policies.md`.
- Architecture Decisions: See `docs/adr/index.md`.
