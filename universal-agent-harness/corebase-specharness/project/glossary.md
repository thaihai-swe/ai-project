# Glossary

> Ownership: `Adopter-owned`  
> Domain and technical vocabulary for the Universal Base Agent Harness.

## Domain Terms

| Term | Definition | Used In |
| - | - | - |
| **Agent Harness** | The runtime scaffolding providing conversational coroutine loops, execution sandboxing, permissions, and event streaming. | Core architecture |
| **Dual-Message DAG** | Architectural pattern maintaining rich internal `AgentMessage` objects while compiling vendor-specific `LLMWireMessage` payloads at dispatch time. | Engine & Provider adapters |
| **Two-Tier Progressive Disclosure** | Strategy where agents start with 8 core Tier-1 primitives (~1,500 tokens) and lazily mount Tier-2 specialized tools on demand. | Tool Registry & Catalog |
| **In-Flight Steering** | Non-blocking out-of-band channel (`agent.steer()`) allowing users to inject guidance into the prompt payload at the next step boundary while tools run. | Engine loop |
| **Approval Broker** | Non-blocking asynchronous coordination mechanism (`ApprovalBroker`) allowing human-in-the-loop confirmation of mutating tools without freezing asyncio. | Permissions & CLI |
| **Prompt-Cache Alignment** | Layout partitioning prompts into Static-Head (immutable) and Dynamic-Tail (mutable) separated by a `cache_control` breakpoint. | Providers (Anthropic, DeepSeek) |
| **Disk Output Offloading** | Intercepting voluminous tool results (>10,000 characters), spooling to disk, and injecting an abbreviated 1,500-char tail preview. | Context Management |
| **Tool Result Pruner** | Historical compaction replacing tool results older than 4 turns with 1-line cryptographic summaries. | Compaction & Memory |
| **ToolCatalog** | Internal catalog storing deferred Tier-2 tools and metadata unmounted until discovered or requested. | Tool Engine / Dynamic Loadout |
| **Dynamic Tool Mounting** | Runtime registration of deferred Tier-2 tools into the active tool registry during an active session turn. | Tool Engine / Progressive Disclosure |
| **Tool Eviction** | Unmounting temporary or Tier-2 tools to revert the active tool registry back to baseline Tier-1 footprint. | Tool Engine / Lifecycle |
| **Turn-Level Schema Diffing** | Comparing active tool signatures between consecutive turns to detect added or evicted tools. | Tool Engine / Provider Schemas |
| **Atomic Swap File** | Writing file content to a temporary sibling file (`.tmp.<uuid>`), flushing with `os.fsync`, and atomically replacing the target via `os.replace`. | Filesystem Suite |
| **Exact-Match Replacement** | Code editing requiring an exact, single occurrence of `old_string` in the target file, preventing ambiguous replacements. | Filesystem Suite / edit |
| **Dual-Engine Grep** | Content search executing system `ripgrep` binary when available, falling back to a pure-Python regex directory walker. | Filesystem Suite / grep |
| **Harness Ignore File** | Project configuration file located at `.agent-harness/.agentignore` defining custom glob patterns excluded from agent traversal. | Filesystem Suite / ignore |

## Technical Terms

| Term | Definition | Used In |
| - | - | - |
| **Process Group** | POSIX session group created via `preexec_fn=os.setsid`, allowing `os.killpg(pgid, SIGKILL)` to terminate all descendant processes. | Sandbox |
| **Path Canonicalization** | Resolving symlinks and relative path segments via `os.path.realpath()` to guarantee targets reside inside `workspace_root`. | Permissions |
| **JSON Healing Pre-pass** | Sanitizing malformed model tool arguments (stripping markdown fences, trailing commas, unquoted keys) before schema validation. | Tools / JSONRepairEngine |
| **EditTargetNotFoundError** | Exception raised when an edit's `old_string` does not match anywhere in the target file. | Filesystem / edit |
| **AmbiguousEditTargetError** | Exception raised when an edit's `old_string` matches multiple locations and `replace_all=False`. | Filesystem / edit |

## Abbreviations

| Abbreviation | Expansion | Context |
| - | - | - |
| **SAD** | System Architecture Document | `docs/SYSTEM_ARCHITECTURE.md` |
| **SDD** | System Design Document | `docs/SYSTEM_DESIGN.md` |
| **PRD** | Product Requirements Document | `docs/UNIVERSAL_AGENT_HARNESS_PRD.md` |
| **HITL** | Human-in-the-Loop | Governance and approval broker |
| **MCP** | Model Context Protocol | External tool interoperability |
| **WAL** | Write-Ahead Logging | SQLite persistence mode |
