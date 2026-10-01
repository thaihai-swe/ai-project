# Universal Base Agent Harness — Technical Documentation

Welcome to the comprehensive technical documentation for the **Universal Base Agent Harness (`agent-harness`)**.

All architecture specifications, product requirements, system designs, decision records, and feature roadmaps are centrally maintained within this `docs/` directory.

---

## Documentation Map

```
docs/
├── README.md                              # This master documentation index
├── UNIVERSAL_AGENT_HARNESS_PRD.md         # Product Requirements Document (PRD v1.2.0)
├── SYSTEM_ARCHITECTURE.md                 # System Architecture Document (SAD v1.0.0)
├── SYSTEM_DESIGN.md                       # Behavioral Design, Protocols & State Machines (SDD v1.0.0)
├── IMPLEMENTATION_PLAN.md                 # Master Feature Implementation Plan (0 to Release v1.0.0)
└── adr/                                   # 19 Architecture Decision Records
    ├── 0000-use-architecture-decision-records.md
    ├── 0001-in-process-event-driven-loop-over-langchain-autogen.md
    ├── 0002-pydantic-v2-and-json-schema-for-tool-contracts.md
    ├── 0003-multi-level-permission-modes-and-path-rules.md
    ├── 0004-subprocess-sandboxing-with-timeout-and-output-caps.md
    ├── 0005-model-context-protocol-mcp-integration.md
    ├── 0006-context-management-via-tool-output-offloading.md
    ├── 0007-four-stage-lifecycle-hooks.md
    ├── 0008-hierarchical-sub-agents-with-isolated-contexts.md
    ├── 0009-dynamic-anthropic-compatible-skill-loading.md
    ├── 0010-dynamic-and-lazy-tool-and-skill-loading.md
    ├── 0011-prompt-cache-alignment-architecture.md
    ├── 0012-pluggable-sandbox-backends-host-vs-container.md
    ├── 0013-event-sourced-session-checkpointing-and-json-healing.md
    ├── 0014-sqlite-session-backend-with-branching-and-wal.md
    ├── 0015-paired-comparative-evals-harness.md
    ├── 0016-session-auto-delta-and-budget-partitioning.md
    ├── 0017-structured-clarification-deliverables-and-pruner.md
    ├── 0018-interactive-approval-broker-and-provider-wire-adapters.md
    └── index.md                           # ADR Catalog and Status Index
```

---

## Core Specifications Breakdown

| Document | Primary Focus & Contents | Target Audience |
| :--- | :--- | :--- |
| **[PRD v1.2.0](UNIVERSAL_AGENT_HARNESS_PRD.md)** | **Product Requirements**: Product vision, 3 target downstream applications (Coding, RAG, DevOps), 15 subsystem specifications, 11-event stream protocol, and 6 non-functional performance SLAs. | Product Managers & System Architects |
| **[System Architecture](SYSTEM_ARCHITECTURE.md)** | **System Architecture**: High-level component topology, the 5 core pillars (Engine, Providers, Tools, Sandbox, Shield), execution boundaries, and asynchronous data flows. | System Architects & Core Engineers |
| **[System Design](SYSTEM_DESIGN.md)** | **System Design**: Master agent coroutine state machine, turn protocols, asynchronous approval broker (`ApprovalBroker`), in-flight steering (`agent.steer`), cancellation (`agent.abort`), and deterministic failure mode analysis. | Core Engineers & Implementers |
| **[Feature Implementation Plan](IMPLEMENTATION_PLAN.md)** | **Implementation Backlog (0 to v1.0.0)**: Exhaustive 60-feature specification, 5 release milestones (v0.1.0 to v1.0.0), acceptance criteria, and 100% PRD requirement-to-feature traceability matrix. | Core Developers & Tech Leads |
| **[ADR Index](adr/index.md)** | **Architecture Decision Records**: 19 formal records documenting the context, trade-offs, and decisions for each architectural pattern. | Technical Reviewers & Architects |

---

## Key Architectural Principles

1. **Zero Framework Bloat**: Pure Python 3.11+ coroutines and Pydantic v2. No multi-layer wrappers or heavyweight framework dependencies.
2. **Tool-Level OS Sandboxing**: Security is enforced at the operating system and process boundary (`preexec_fn=os.setsid`, `os.killpg(SIGKILL)`), not via prompt-level hoping.
3. **Dynamic Progressive Tool Disclosure**: Agents start with 8 Tier-1 primitives (~1,500 tokens). Specialized tools are mounted lazily on-demand via `skill(name)` or `tool_search(query)`.
4. **Prompt-Cache Alignment**: Prompts are structured into Static-Head (immutable) and Dynamic-Tail (mutable) separated by a `cache_control` breakpoint, enabling up to 90% caching discounts.
5. **Deterministic Replayability & $0 CI Testing**: Designed from day one to be 100% testable offline using `MockLLMProvider`, verifying multi-turn loops, tool branching, steering, and sandboxing without spending a single API token.

---
*(Registry maintained under ADR 0000)*
