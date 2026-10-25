# Requirement-to-Work Traceability Starter
The normative 20 documents and accepted ADRs remain the authoritative sources. This file maps high-risk system obligations to the delivery plan without inventing individual requirement IDs from documents that may not assign them.

| Design source | Obligation | Work IDs | Gate | Evidence |
|---|---|---|---|---|
| DOC-005 | 13-state lifecycle, cancel/steer | CORE-004–006 | G02 | transition/race matrix |
| DOC-006 | stable APIs, typed events, provider negotiation | CORE-001–006 | G01–02 | API/schema fixtures |
| DOC-007 + ADR-001/002/004/005/007 | durable journal, cursor gaps, safe recovery | DUR-001–004 | G05 | crash/replay matrix |
| DOC-008 + ADR-003/008 | immutable messages, trust/provenance/context | CORE-001, CTX-001–003 | G04 | context fixture suite |
| DOC-009 + ADR-010 | scoped plugin lifecycle | EXT-001–002 | G06 | plugin isolation suite |
| DOC-010 | tool execution effects and scheduling | TOOL-001–002 | G03 | concurrency/error tests |
| DOC-011 + ADR-006 | fail-closed policy and approvals | SEC-001–002 | G03 | adversarial auth |
| DOC-012 | sandbox and infrastructure boundaries | INF-001–002 | G07 | isolation/adapter tests |
| DOC-013 | memory, persistence, artifacts | INF-002, INF-005 | G07 | retention and tenancy |
| DOC-014 | MCP and skills | INF-003–004 | G07 | protocol compatibility, instruction trust, authorization |
| DOC-015 | evaluation design | EVAL-001–003 | G09 | reproducible reports |
| DOC-016 | observability | OPS-001–002 | G08 | telemetry/runbook drills |
| DOC-017 | multi-domain interoperability | APP-001–004 | G10 | scenario fixtures |
| DOC-020 + ADR-009 | compatibility, versioning, migration | REL-001–003 | G11 | upgrades/rollback |

## Unified configuration traceability

| Requirements | Work items | Acceptance focus |
|---|---|---|
| UAH-CFG-01/02/03 | CFG-001, CAP-001 | state inheritance, dependency rejection, privilege bounds |
| UAH-CFG-04, UAH-RUN-01 | CFG-002, DUR-CFG-001 | immutable snapshot and safe resume |
| UAH-MEM-01 | MEM-001 | memory modes separate from journal |
| UAH-CAP-01 | SKILL-001, CAP-001, TOOL-001 | skill never grants tool permission |
| UAH-EVAL-01 | EVAL-CFG-001, OPT-001 | single test runner, optional optimizer |
| UAH-SEC-01 | SEC-001, CFG-001 | policy enforcement is non-disableable |

Map final feature IDs to test cases in the engineering tracker during P00; the table is the initial baseline, not execution evidence.

