# DOC-018 — Implementation Roadmap
**Design release:** v0.8.0 | **Status:** Proposed, implementation on hold | **Owner:** Architecture / Engineering

## Purpose and boundaries
Order delivery by dependency and verifiable risk, without modifying the approved public design contracts. Milestones are conditional; dates and effort estimates are intentionally not invented.

## Release sequence and gates
| Gate | Dependency | Deliverable | Acceptance evidence (future) |
|---|---|---|---|
| G0 — Design sign-off | DOC-001–020 and ADRs | Accepted normative contract set | 0 blocking decisions, signed architecture review |
| G1 — Kernel contracts | G0 | immutable message, run, event, tool and provider contracts | type/schema compatibility and mock-provider tests |
| G2 — Agent runtime | G1 | DOC-005 lifecycle, event emission, steering, cancel | deterministic state-transition matrix tests |
| G3 — Secure tools | G2 | authorization gate, tool scheduler, policy-failure behavior | negative authorization and non-bypass tests |
| G4 — Durable runtime | G3 | journal adapter, transactions, leases, replay and recovery | crash-injection, fencing and UNCERTAIN effect tests |
| G5 — Extension services | G1–G4 | context, tools, memory, MCP, skills, subagents | contract tests and privilege-boundary tests |
| G6 — Application profiles | G5 | RAG, coding, workflow compatibility demonstrations | same kernel, isolated tool catalogs, no domain imports in core |
| G7 — Production readiness | G6 | observability, release and compatibility evidence | load, security, operational and rollback reviews |

## Dependencies and risk register
1. No durable effectful tool execution before intent journaling and unknown-effect handling are designed and tested.
2. No untrusted code execution without stronger sandbox controls than POSIX process groups.
3. No multi-tenant launch without per-tenant authorization and provenance enforcement.
4. No automated harness optimization in production without evaluation gates, version pinning and rollback.

## Exit criteria
Each gate requires owner, reviewer, reproducible evidence, versioned change log and a go/no-go decision. Failing one gate does not imply other features are approved.

## Cross-document and verification rules
- Normative lifecycle: DOC-005; public API: DOC-006; authoritative journal: DOC-007; messages and context: DOC-008.
- Kernel authorization occurs before any external tool invocation; reauthorization occurs after resume or security-context changes (DOC-011).
- Persistence of an intent does not prove its external side effect succeeded. Unknown results are reconciled or suspended, never blindly retried.
- All acceptance criteria in this library are **design specifications**, not evidence of passing implementation tests.
