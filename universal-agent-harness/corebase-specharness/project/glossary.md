# Glossary

> Ownership: `Adopter-owned`

Project-wide vocabulary. Domain-specific vocabulary belongs in
`corebase-specharness/memories/domain/glossary.md`.

## Domain Terms

| Term | Definition | Used In |
|-|-|-|
| Agent run | One execution lifecycle managed by the proposed runtime | Product requirements, runtime design |
| Durable run | Run whose state and effect ordering are recorded for recovery; external effects may remain uncertain | `docs/01-requirements/PRODUCT_REQUIREMENTS.md` |
| Capability | Declared behavior an adapter or optional service can provide and the runtime may negotiate | Architecture and configuration design |

## Technical Terms

| Term | Definition | Used In |
|-|-|-|
| Kernel | Proposed minimal execution loop and enforcement boundary | System architecture |
| Effective configuration (T-01) | Immutable validated result of resolving developer-owned configuration, pinned to a run | Configuration design; S0 contract |
| Deny-all policy | Restrictive policy that authorizes no tool effects unless an explicit host policy is supplied | DOC-006; S0 core-only baseline |
| Adapter | Optional implementation of a kernel or service contract | System architecture |
| Trust boundary | Boundary separating trusted caller context from untrusted provider, retrieval, or tool content | System architecture |

## Abbreviations

| Abbreviation | Expansion | Context |
|-|-|-|
| SDK | Software Development Kit | Product vision |
| MCP | Model Context Protocol | Platform design |
| ADR | Architecture Decision Record | `docs/adr/` |

## Naming Conventions

| Domain Concept | Code Name | Pattern | Example |
|-|-|-|-|
| Architecture layers | Kernel / platform services / infrastructure adapters / evaluation | Lowercase descriptive names in design documents |
| Architecture decisions | ADR-NNN | `docs/adr/ADR-NNN-<slug>.md` |

## Forbidden Terms

| Avoid | Use Instead | Reason |
|-|-|-|
| Implemented/available (for proposed SDK features) | Proposed/designed | README says SDK implementation is not present |
| Exactly-once external side effects | Explicitly uncertain/reconciled effects | Durable side-effect design does not promise exactly-once behavior |

## Status & Phase Vocabulary

| Term | Meaning |
|-|-|
| Proposed | Described as a target design, not verified implementation | Product and architecture documents |
| Design baseline | Current documented design source; approval status varies by document | Requirements and design documents |
