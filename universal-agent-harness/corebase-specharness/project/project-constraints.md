# Project Constraints

> Ownership: `Adopter-owned`

Repository evidence draft: this project is a design-only archive for a proposed Python SDK plus bundled SpecHarness tooling. No SDK runtime pin, CI workflow, package manifest, deployment setup, or adopter compliance profile was found. Product-specific entries remain `[UNKNOWN]` pending adopter review.

## Performance Budgets

| Metric | Budget | Measurement | Enforcement |
|-|-|-|-|
| API response time (p95) | `[UNKNOWN]` | `[USER REVIEW NEEDED]` | No implemented API or benchmark in this repository |
| Availability / uptime | `[UNKNOWN]` | `[USER REVIEW NEEDED]` | No deployment exists |
| Recovery objectives | `[UNKNOWN]` | `[USER REVIEW NEEDED]` | Design defines recovery concepts, not adopter targets |
| Cost / token budgets | `[UNKNOWN]` | `[USER REVIEW NEEDED]` | No adopter workload or budget provided |

## Compliance Requirements

| Standard | Scope | Key Requirements | Verification |
|-|-|-|-|
| Compliance requirements | `[UNKNOWN]` | `[USER REVIEW NEEDED]` | No compliance standard is declared |

## Security Requirements

- Authentication model: Application-owned; proposed runtime binds caller-provided identity. Adopter confirmation: `[USER REVIEW NEEDED]`.
- Authorization model: Proposed design requires authorization before tool dispatch and fails closed for sensitive/effectful tools; implementation not present. Adopter confirmation: `[USER REVIEW NEEDED]`.
- Data classification: `[UNKNOWN]`.
- Encryption requirements: `[UNKNOWN]`.
- Secret management: `[UNKNOWN]`; no live provider credentials configured in the repository.
- Audit logging: Proposed typed events and durable records are described; adopter retention and redaction requirements are `[UNKNOWN]`.

## Deployment Model

- Environments: `[UNKNOWN]`.
- Release cadence: `[UNKNOWN]`.
- Deployment method: `[UNKNOWN]`; proposed SDK is not implemented or deployed.
- Rollback strategy: `[UNKNOWN]`.
- Feature flags: `[UNKNOWN]`.

## Technology Constraints

### Approved

| Category | Approved Options |
|-|-|
| Languages | Python proposed for SDK; Python 3.10+ documented for bundled SpecHarness tooling |
| Frameworks | `[UNKNOWN]`; no SDK implementation/framework selected |
| Databases | `[UNKNOWN]`; optional backends described, none configured |
| Infrastructure | `[UNKNOWN]` |

### Forbidden

| Technology | Reason |
|-|-|
| | |

### Version Requirements

-

## Operational Constraints

- Uptime SLA:
- Monitoring:
- Alerting:
- On-call:
- Incident response:

## Accessibility Requirements

- Standard:
- Inspection tools:
- Key requirements:

## Budget & Resource Constraints

-
