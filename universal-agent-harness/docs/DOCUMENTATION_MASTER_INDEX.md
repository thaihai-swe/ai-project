# Documentation Index

This index lists documents that **actually exist** in the repository. All are design material: no implementation, runnable SDK, or test results are provided.

## Start here

1. [Product overview](00-product/COMPLETE_PRODUCT_EXPLANATION.md) — plain-language explanation and capabilities.
2. [Product vision and scope](00-product/PRODUCT_VISION_AND_SCOPE.md) — intended audience and boundaries.
3. [Product requirements](01-requirements/PRODUCT_REQUIREMENTS.md) — existing PRD; no extra feature-specific files have been added.
4. [Product architecture overview](02-architecture/PRODUCT_ARCHITECTURE_OVERVIEW.md) — major responsibilities.
5. [System architecture](02-architecture/SYSTEM_ARCHITECTURE.md) — layers and contracts.
6. [Kernel design](03-design/kernel/KERNEL_DESIGN.md) — runtime mechanics.
7. [Architecture decision register](adr/DECISION_REGISTER.md) — recorded decisions.

## Existing design documents

| ID | Category | Document | Purpose |
|---|---|---|---|
| DOC-001 | Product | [PRODUCT_VISION_AND_SCOPE.md](00-product/PRODUCT_VISION_AND_SCOPE.md) | Product intent, users, scope |
| DOC-002 | Requirements | [PRODUCT_REQUIREMENTS.md](01-requirements/PRODUCT_REQUIREMENTS.md) | PRD and existing functional/non-functional requirements |
| DOC-003 | Architecture | [SYSTEM_ARCHITECTURE.md](02-architecture/SYSTEM_ARCHITECTURE.md) | Architecture layers, dependency boundaries |
| DOC-004 | Decisions | [ARCHITECTURE_DECISIONS.md](adr/ARCHITECTURE_DECISIONS.md) | Architectural decision process and unresolved proposals |
| DOC-005 | Kernel | [KERNEL_DESIGN.md](03-design/kernel/KERNEL_DESIGN.md) | Kernel behavior and lifecycle |
| DOC-006 | Kernel | [PUBLIC_API_AND_CONTRACTS.md](03-design/kernel/PUBLIC_API_AND_CONTRACTS.md) | Public SDK interfaces and event contracts |
| DOC-007 | Kernel | [RUN_STATE_AND_EVENT_MODEL.md](03-design/kernel/RUN_STATE_AND_EVENT_MODEL.md) | Run state, journal and recovery |
| DOC-008 | Kernel | [CONTEXT_AND_MESSAGE_MODEL.md](03-design/kernel/CONTEXT_AND_MESSAGE_MODEL.md) | Context assembly and canonical messages |
| DOC-009 | Platform | [EXTENSION_AND_PLUGIN_SYSTEM.md](03-design/platform/EXTENSION_AND_PLUGIN_SYSTEM.md) | Extensibility and plugin activation |
| DOC-010 | Platform | [TOOL_EXECUTION_AND_SCHEDULING.md](03-design/platform/TOOL_EXECUTION_AND_SCHEDULING.md) | Tool execution, effects and scheduling |
| DOC-011 | Platform | [SECURITY_AND_GOVERNANCE.md](03-design/platform/SECURITY_AND_GOVERNANCE.md) | Trust, authorization and permissions |
| DOC-012 | Platform | [SANDBOX_AND_INFRASTRUCTURE_ADAPTERS.md](03-design/platform/SANDBOX_AND_INFRASTRUCTURE_ADAPTERS.md) | Adapters and execution isolation |
| DOC-013 | Platform | [PERSISTENCE_MEMORY_AND_ARTIFACTS.md](03-design/platform/PERSISTENCE_MEMORY_AND_ARTIFACTS.md) | Persistence, scoped memory, artifacts |
| DOC-014 | Platform | [SKILLS_AND_MCP.md](03-design/platform/SKILLS_AND_MCP.md) | Skills and MCP |
| DOC-015 | Quality | [EVALUATION_AND_TEST_STRATEGY.md](04-quality/EVALUATION_AND_TEST_STRATEGY.md) | Offline tests and evaluation |
| DOC-016 | Quality | [OBSERVABILITY_AND_OPERATIONS.md](04-quality/OBSERVABILITY_AND_OPERATIONS.md) | Monitoring and operations |
| DOC-017 | Guides | [APPLICATION_INTEGRATION_GUIDE.md](06-guides/APPLICATION_INTEGRATION_GUIDE.md) | SDK composition in consuming applications |

## Additional architecture and design references

- [Product architecture overview](02-architecture/PRODUCT_ARCHITECTURE_OVERVIEW.md)
- [Kernel ownership and boundaries](03-design/kernel/KERNEL_ARCHITECTURE_AND_BOUNDARIES.md)
- [Capability and plugin model](03-design/platform/supplements/CAPABILITY_AND_PLUGIN_MODEL.md)
- [Universal configuration system](03-design/platform/supplements/UNIVERSAL_CONFIGURATION_SYSTEM.md)
- [Optional harness optimization design](04-quality/HARNESS_OPTIMIZATION_DESIGN.md)
- [Application integration guide](06-guides/APPLICATION_INTEGRATION_GUIDE.md)
- [Numbered Mermaid diagram sources](../visualizations/diagrams/)

## Scope and navigation rules

- Document IDs DOC-001 through DOC-017 are retained to keep existing technical cross-references meaningful.
- This index lists only included documents, rather than presumed future documentation.
- Only the existing PRD and architecture/design documents are indexed; additional feature or tracking documents were not introduced.
- This repository describes an embeddable SDK: application-level RAG, coding, research and workflows are outside the SDK.
- All numbered diagrams are maintained as editable Mermaid code in one `*.source.md` file per diagram. VIS-016 remains retired.
- Runtime sequence counters and recovery compatibility checks are implementation concepts, not documentation or release edition tracking.
