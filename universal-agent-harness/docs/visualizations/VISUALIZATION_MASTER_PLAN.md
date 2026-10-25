# Controlled Architecture Visualization Registry
**Design version:** 1.1.0 planning supplement | **Status:** Review-controlled diagrams

| ID | View | Normative owner | Source |
|---|---|---|---|
| VIS-001 | System context | DOC-003 | `sources/VIS-001.md` |
| VIS-002 | Logical layers | DOC-003 | `sources/VIS-002.md` |
| VIS-003 | Kernel internals | DOC-003 | `sources/VIS-003.md` |
| VIS-004 | 13-state lifecycle | DOC-005 | `sources/VIS-004.md` |
| VIS-005 | End-to-end execution | DOC-002/DOC-020 | `sources/VIS-005.md` |
| VIS-006 | Durable recovery | DOC-007 | `sources/VIS-006.md` |
| VIS-007 | Persistence ERD | DOC-007 | `sources/VIS-007.md` |
| VIS-008 | Message model | DOC-008 | `sources/VIS-008.md` |
| VIS-009 | Context pipeline | DOC-008 | `sources/VIS-009.md` |
| VIS-010 | Security trust boundaries | DOC-011 | `sources/VIS-010.md` |
| VIS-011 | Authorization flow | DOC-011 | `sources/VIS-011.md` |
| VIS-012 | Extension lifecycle | DOC-009 | `sources/VIS-012.md` |
| VIS-013 | Single-host deployment | DOC-012 | `sources/VIS-013.md` |
| VIS-014 | Event replay | DOC-007 | `sources/VIS-014.md` |
| VIS-015 | Application capabilities | DOC-017 | `sources/VIS-015.md` |
| VIS-016 | Subagent delegation | DOC-014 | `sources/VIS-016.md` |
| VIS-017 | Ports and plugins | DOC-009 | `sources/VIS-017.md` |
| VIS-018 | Observability | DOC-016 | `sources/VIS-018.md` |
| VIS-019 | Evaluation lifecycle | DOC-015 | `sources/VIS-019.md` |
| VIS-020 | Requirements traceability | DOC-002/DOC-020 | `sources/VIS-020.md` |

## Diagram governance
Diagrams are editable Mermaid; no image-render outputs are required for normative review. Final approval requires checking every edge against owning documents, tagging the approval status, and recording revisions. These drafts are NOT proof of a functioning system.

## Added detailed design and delivery views (VIS-021–035)
| ID | Visualization | Owner | Source |
|---|---|---|---|
| VIS-021 | Package dependency topology | DOC-003/DOC-009 | `sources/VIS-021.md` |
| VIS-022 | Phase dependency and critical path | DOC-018 | `sources/VIS-022.md` |
| VIS-023 | Product milestone release train | DOC-018 | `sources/VIS-023.md` |
| VIS-024 | Provider capability negotiation | DOC-006 | `sources/VIS-024.md` |
| VIS-025 | Execution policy trust-boundary sequence | DOC-010/DOC-011 | `sources/VIS-025.md` |
| VIS-026 | Crash windows and side-effect uncertainty | DOC-007 | `sources/VIS-026.md` |
| VIS-027 | Evidence and trust provenance | DOC-008 | `sources/VIS-027.md` |
| VIS-028 | Context compaction and artifact offloading | DOC-008/DOC-013 | `sources/VIS-028.md` |
| VIS-029 | Plugin install/activation failure modes | DOC-009 | `sources/VIS-029.md` |
| VIS-030 | Infrastructure deployment modes | DOC-012 | `sources/VIS-030.md` |
| VIS-031 | Observability data plane | DOC-016 | `sources/VIS-031.md` |
| VIS-032 | Continuous evaluation and release evidence | DOC-015/DOC-018 | `sources/VIS-032.md` |
| VIS-033 | RAG and coding app capability boundary | DOC-017 | `sources/VIS-033.md` |
| VIS-034 | Approval survives durable suspension | DOC-005/DOC-007/DOC-011 | `sources/VIS-034.md` |
| VIS-035 | Versioning and migration matrix | DOC-020 | `sources/VIS-035.md` |

**Render rule:** Editable Mermaid is source of truth; PNG overviews are convenience images. Source diagrams are design sketches until reviewed against normative contracts.
