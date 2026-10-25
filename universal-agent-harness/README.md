# Universal Agent Harness

**Model-agnostic, embeddable AI agent runtime — architecture and design documentation.**

This repository describes a proposed reusable Python SDK for executing agent runs consistently across multiple developer-built AI applications. It is a **design repository**, not yet a runnable framework: the ZIP does not contain SDK source code, executable tests, example applications, or deployment packages.

## What the product is

Universal Agent Harness separates application-defined behavior from common agent execution mechanics. A calling application owns its use case (for example, RAG, coding, research or enterprise workflows), supplies an explicit `HarnessConfig`, and chooses optional tools and services. The library supplies a small execution kernel with defined provider/tool interfaces, lifecycle states, typed events, bounded context and security enforcement. Durable runs and broader capabilities are optional composable services, not mandatory infrastructure for a minimal text run.

**Proposed distribution boundaries:**

- `agent-harness-core`: dependency-light asynchronous run engine, contracts, event model and enforcement points.
- `agent-harness-extensions`: opt-in adapters and services such as journaling, memory, artifacts, skills, MCP and isolated executors.
- `agent-harness-evals`: offline conformance, regression checks, evaluations and optional optimization.

No built-in subagent orchestrator, agent profile registry, hosted control plane, domain-specific RAG pipeline or coding IDE is planned.

## Read the documentation

| Read in order | Document | What you will learn |
|---|---|---|
| 1 | [Complete product explanation](docs/00-product/COMPLETE_PRODUCT_EXPLANATION.md) | Product purpose, intended use and capabilities |
| 2 | [Vision and scope](docs/00-product/PRODUCT_VISION_AND_SCOPE.md) | Who it is for and what it excludes |
| 3 | [Product requirements](docs/01-requirements/PRODUCT_REQUIREMENTS.md) | Existing functional, non-functional and configuration requirements |
| 4 | [Architecture overview](docs/02-architecture/PRODUCT_ARCHITECTURE_OVERVIEW.md) | High-level component responsibilities |
| 5 | [System architecture](docs/02-architecture/SYSTEM_ARCHITECTURE.md) | Layers and dependency boundaries |
| 6 | [Kernel design](docs/03-design/kernel/KERNEL_DESIGN.md) | Execution loop and lifecycle |
| 7 | [API contracts](docs/03-design/kernel/PUBLIC_API_AND_CONTRACTS.md) | Consumer interfaces and events |
| 8 | [Documentation index](docs/DOCUMENTATION_MASTER_INDEX.md) | All existing documents and their owners |

## Project layout

```text
universal-agent-harness/
├── README.md
├── docs/
│   ├── 00-product/             # Product explanation, vision and scope
│   ├── 01-requirements/        # Existing PRD (no new feature-specific files)
│   ├── 02-architecture/        # System and product architecture
│   ├── 03-design/
│   │   ├── kernel/             # Execution, contracts, state and context
│   │   └── platform/           # Pluggable services and design supplements
│   ├── 04-quality/            # Evaluation, testing, observability, optimization
│   ├── 06-guides/             # Application integration guidance
│   ├── adr/                   # ADRs and consolidated decision register
│   └── DOCUMENTATION_MASTER_INDEX.md
└── visualizations/
    └── diagrams/              # One self-contained VIS-XXX.source.md per diagram
```

## Architecture rules

- Keep the kernel independent from optional extensions/evaluations and domain applications.
- Run without domain tools, Docker, a vector database or other optional infrastructure when not needed.
- Treat model/tool/retrieval content as untrusted; tool authorization stays in the kernel execution path and fails closed where necessary.
- Do not promise exactly-once external side effects. Record intent and reconcile uncertain outcomes for durable execution.
- Pin immutable effective configuration for a run, including its security restrictions and selected adapter identities.
- Preserve the distinction between designed contracts and behavior actually verified by code.

## Diagrams

Every maintained visualization is a Markdown file containing its own Mermaid diagram. Open `visualizations/diagrams/VIS-XXX-*/VIS-XXX.source.md` in a Markdown viewer with Mermaid support. There are no generated PNG/SVG exports. Diagram IDs are retained; `VIS-016` is retired. `VIS-035` now illustrates run-snapshot recovery checks rather than a version-management policy.

## Current scope and exclusions

The existing PRD remains the sole requirements document; no separate feature-specification catalog or requirements-traceability register was added. The index and README link only to documents in this ZIP. Document edition labels and release/version-management artifacts were removed. Internal runtime counters, stored schema identifiers and compatibility checks remain when needed for correct state handling; these are **technical contracts**, not repository release management.

**Status:** Architecture/design documentation for review. No claims of completed engineering work or formal production validation are made.
