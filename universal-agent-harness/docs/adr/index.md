# Universal Base Agent Harness — ADR Index

This directory contains the formal record of all significant architectural, technical, and security decisions governing the **Universal Base Agent Harness SDK (`agent-harness`)**.

| ADR ID | Title | Status | Date | Area | Reference Source |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **[ADR 0000](./0000-use-architecture-decision-records.md)** | Use Architecture Decision Records (ADRs) | Accepted | 2025-09-30 | Governance | Architecture Standard |
| **[ADR 0001](./0001-in-process-event-driven-loop-over-langchain-autogen.md)** | Adopt In-Process Event-Driven Loop Over LangChain/AutoGen | Accepted | 2025-09-30 | Architecture | Core Loop |
| **[ADR 0002](./0002-pydantic-v2-and-json-schema-for-tool-contracts.md)** | Use Pydantic v2 and Automated JSON Schema for Tool Contracts | Accepted | 2025-09-30 | Tools / Typing | OpenHarness |
| **[ADR 0003](./0003-multi-level-permission-modes-and-path-rules.md)** | Multi-Level Permission Modes, Path Rules & Command Safety | Accepted | 2025-09-30 | Security / Governance | OpenHarness / DeepAgents |
| **[ADR 0004](./0004-subprocess-sandboxing-with-timeout-and-output-caps.md)** | Subprocess Sandboxing with Timeouts, Process Groups & Output Caps | Accepted | 2025-09-30 | Sandbox / Reliability | OpenHarness |
| **[ADR 0005](./0005-model-context-protocol-mcp-integration.md)** | Integrate Anthropic Model Context Protocol (MCP) | Accepted | 2025-09-30 | Extensibility / Protocol | Strands SDK / OpenHarness |
| **[ADR 0006](./0006-context-management-via-tool-output-offloading.md)** | Context Management via Tool Output Offloading to Disk | Accepted | 2025-09-30 | Context / Memory | DeepAgents |
| **[ADR 0007](./0007-four-stage-lifecycle-hooks.md)** | Four-Stage Granular Lifecycle Hooks | Accepted | 2025-09-30 | Extensibility / Lifecycle | pi-agent-core |
| **[ADR 0008](./0008-hierarchical-sub-agents-with-isolated-contexts.md)** | Hierarchical Sub-Agents with Isolated Context Windows | Accepted | 2025-09-30 | Multi-Agent / Swarm | DeepAgents / OpenHarness |
| **[ADR 0009](./0009-dynamic-anthropic-compatible-skill-loading.md)** | Dynamic Anthropic-Compatible Skill Loading (SKILL.md) | Accepted | 2025-09-30 | Skills / Context | OpenHarness / Anthropic |
| **[ADR 0010](./0010-dynamic-and-lazy-tool-and-skill-loading.md)** | Dynamic and Lazy Loading for Tools and Skills | Accepted | 2025-09-30 | Performance / Cost Optimization | pi-agent-core / OpenHarness |
| **[ADR 0011](./0011-prompt-cache-alignment-architecture.md)** | Prompt-Cache Alignment Architecture (Static-Head / Dynamic-Tail) | Accepted | 2025-09-30 | Cost Optimization / Caching | Anthropic / DeepSeek |
| **[ADR 0012](./0012-pluggable-sandbox-backends-host-vs-container.md)** | Pluggable Sandbox Backends (Host Subprocess vs Docker Container) | Accepted | 2025-09-30 | Security / Virtualization | Docker / gVisor |
| **[ADR 0013](./0013-event-sourced-session-checkpointing-and-json-healing.md)** | Event-Sourced Session Checkpointing & Deterministic JSON Healing | Accepted | 2025-09-30 | Reliability / Recovery | Event Sourcing / json_repair |
| **[ADR 0014](./0014-sqlite-session-backend-with-branching-and-wal.md)** | SQLite Session Backend with Branching, Forking & WAL Snapshots | Accepted | 2025-09-30 | Storage / Branching | pi-session-backends |
| **[ADR 0015](./0015-paired-comparative-evals-harness.md)** | Paired Comparative Behavioral Evaluation Harness | Accepted | 2025-09-30 | Evals / Benchmarking | pi-evals / vitest-evals |
| **[ADR 0016](./0016-session-auto-delta-and-budget-partitioning.md)** | SHA-256 Session Auto-Delta & Must/Should Budget Partitioning | Accepted | 2025-09-30 | Context / Efficiency | open-coding-agent |
| **[ADR 0017](./0017-structured-clarification-deliverables-and-pruner.md)** | Structured Clarification, Deliverable Presentation & Tool Result Pruning | Accepted | 2025-09-30 | UX / Context Pruning | deepseek-harness (`ask-user`, `present`, `pruner`) |
| **[ADR 0018](./0018-interactive-approval-broker-and-provider-wire-adapters.md)** | Interactive Approval Broker & Provider Wire Protocol Adapters | Accepted | 2025-09-30 | Governance / Architecture | deepseek-harness / Anthropic / OpenAI |

---
*(Registry maintained in accordance with ADR 0000)*
