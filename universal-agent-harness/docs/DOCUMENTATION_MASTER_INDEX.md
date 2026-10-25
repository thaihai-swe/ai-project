# Universal Agent Harness — Documentation Master Index

**Document ID:** DOC-000  
**Version:** 0.7.0
**Status:** Draft for review  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Purpose:** Governs the document library, creation order, source traceability and approval workflow.

## 1. Scope and authority

This index defines the planned documentation for a composable, model-agnostic agent runtime. It is the navigation and governance document, **not** a substitute for the PRD or detailed technical specifications. The proposed design has three architectural layers:

1. **Universal Agent Kernel** — execution loop, lifecycle, provider and tool contracts, events, run identifiers, cancellation, steering.
2. **Pluggable Platform Services** — persistence, context, security/policy, sandbox coordination, skills, MCP, memory, artifacts, delegation, evaluation integration.
3. **Infrastructure Adapters** — concrete provider transports, durable stores, isolated executors, external service integrations, with dependencies pointing inward toward contracts.

The proposed distributable Python packages are `agent-harness-core`, `agent-harness-extensions`, and `agent-harness-evals`. `agent-harness-core` MUST NOT import the other two. Infrastructure adapters live inside extensions or separately installable add-ons; they are **not** a mandatory fourth distribution. External applications compose capabilities, rather than modifying the kernel.

## 2. Document catalog (20 planned documents)

| ID | Stage | File | Scope | Status |
|---|---|---|---|---|
| DOC-001 | Foundation | `01-foundation/PRODUCT_VISION_AND_SCOPE.md` | Vision, target users, use cases, boundaries, non-goals, success | Draft created |
| DOC-002 | Foundation | `01-foundation/UNIVERSAL_AGENT_HARNESS_PRD.md` | Normative functional/non-functional requirements and acceptance | Planned |
| DOC-003 | Foundation | `01-foundation/SYSTEM_ARCHITECTURE.md` | Layers, dependencies, diagrams, ownership | Planned |
| DOC-004 | Foundation | `01-foundation/ARCHITECTURE_DECISIONS.md` | ADR governance and decision index | Planned |
| DOC-005 | Kernel | `02-kernel/KERNEL_DESIGN.md` | Loop and lifecycle state machine | Design-complete draft v0.4.0; awaiting approval |
| DOC-006 | Kernel | `02-kernel/PUBLIC_API_AND_CONTRACTS.md` | Public interfaces and compatibility | Design-complete draft v0.5.0; awaiting approval |
| DOC-007 | Kernel | `02-kernel/RUN_STATE_AND_EVENT_MODEL.md` | Run/session state, checkpoint and event semantics | Design-complete draft v0.6.0; awaiting approval |
| DOC-008 | Kernel | `02-kernel/CONTEXT_AND_MESSAGE_MODEL.md` | Message transformations and context budgets | Design-complete draft v0.7.0; awaiting approval |
| DOC-009 | Platform | `03-platform/EXTENSION_AND_PLUGIN_SYSTEM.md` | Composition, discovery, lifecycle, dependency handling | Planned |
| DOC-010 | Platform | `03-platform/TOOL_EXECUTION_AND_SCHEDULING.md` | Dispatch, concurrency, effects, retries, idempotency | Planned |
| DOC-011 | Platform | `03-platform/SECURITY_AND_GOVERNANCE.md` | Identity, authorization, isolation and trust boundaries | Planned |
| DOC-012 | Platform | `03-platform/SANDBOX_AND_INFRASTRUCTURE_ADAPTERS.md` | Process and container execution, transports, stores | Planned |
| DOC-013 | Platform | `03-platform/PERSISTENCE_MEMORY_AND_ARTIFACTS.md` | Storage, durable memory, artifacts and provenance | Planned |
| DOC-014 | Platform | `03-platform/SKILLS_MCP_AND_SUBAGENTS.md` | Optional skills, MCP and delegated runs | Planned |
| DOC-015 | Quality | `04-quality/EVALUATION_AND_TEST_STRATEGY.md` | Unit/integration/security evals and A/B tests | Planned |
| DOC-016 | Quality | `04-quality/OBSERVABILITY_AND_OPERATIONS.md` | Telemetry, supportability, resource limits, recovery | Planned |
| DOC-017 | Quality | `04-quality/APPLICATION_INTEGRATION_GUIDE.md` | RAG, coding, workflow and SRE application composition | Planned |
| DOC-018 | Delivery | `05-delivery/IMPLEMENTATION_ROADMAP.md` | Sequenced milestones and dependencies | Planned |
| DOC-019 | Delivery | `05-delivery/IMPLEMENTATION_PLAN.md` | Implementable slices, tests and completion criteria | Planned |
| DOC-020 | Delivery | `05-delivery/RELEASE_AND_COMPATIBILITY_POLICY.md` | Versioning, migrations and compatibility | Planned |

All paths in the catalog are relative to `docs/`. **Do not treat planned files as existing or approved.**

## 3. Authorship and review sequence

Create and review documents one at a time in numeric order. The current iteration includes DOC-000 (this index) and DOC-001 (product vision). Subsequent documents should not be auto-generated as placeholder specifications. For each document:

1. Extract applicable language from provided legacy documents, retaining attribution and terminology.
2. Declare which content is **source-derived**, **proposed**, or **unresolved**.
3. Draft requirements, interfaces, diagrams and testable acceptance criteria at the appropriate abstraction level.
4. Check coherence against all approved documents and record new architecture decisions as ADR proposals.
5. Submit for user review; incorporate changes; only then label **Approved**.
6. Update this index, cross-references, and a concise decision/change log.

Status vocabulary: **Planned** (not drafted), **Draft** (authored, awaiting approval), **Approved** (reviewed), **Superseded** (replaced). "Implemented" and "Verified" describe code/test evidence, not document approval.

## 4. Cross-document ownership rules

- DOC-001 defines product intent; DOC-002 owns normative requirements; DOC-003 owns component boundaries.
- DOC-004 records decisions and ADR references. Never claim historical ADR text has been reviewed unless supplied.
- DOC-005–008 own kernel behavior and contracts, with no application-specific tooling mandated by the kernel.
- DOC-009–014 own optional services and adapters, including their security and persistence semantics.
- DOC-015–017 own verification and integration guidance; DOC-018–020 own execution planning and version policy.
- Interface names may be proposed in design documents; only DOC-006 formalizes stable public API contracts.
- Security and durability assertions must be testable and cannot be inferred from a tool's name or operating-system process-group behavior.

## 5. Existing artifacts and provenance

Legacy documents copied to `docs/legacy/` without edits:

- `UNIVERSAL_AGENT_HARNESS_PRD.md` — v1.2.0, marked approved for implementation by the source document.
- `SYSTEM_ARCHITECTURE.md` — v1.0.0, original standard harness architecture.
- `SYSTEM_DESIGN.md` — v1.0.0, original behavior/state-machine specification.

The original documents refer to `IMPLEMENTATION_PLAN.md` and **19 ADRs**; these were not provided. Do not fabricate them. Original completion and benchmark claims have not been independently verified by a source-code audit.

## 6. Architecture rules, provisional until architecture approval

- Keep kernel runtime small and independent of domain tool implementations.
- Allow zero mandatory domain tools; application profiles choose capabilities.
- Distinguish OS process management from security isolation.
- Separate authoritative event/run history from model context and long-term memory.
- Treat external content as untrusted and preserve retrieval/artifact provenance.
- Enforce permissions outside of prompts, including tenant/resource scope.
- Support durable, auditable execution with explicit side-effect retry policies.
- Prefer first-principles Python orchestration rather than a required high-level agent framework. Revisit blanket dependency prohibitions with documented rationale.
- Keep evals independent of production runtime and publish measurements with reproducible methodology.

## 7. Deliverable checklist

- [x] DOC-000 Documentation Master Index drafted
- [x] DOC-001 Product Vision and Scope drafted
- [ ] DOC-001 reviewed and approved
- [ ] DOC-002 PRD rewritten and reviewed
- [ ] DOC-003 Architecture rewritten and reviewed
- [ ] DOC-004 ADR index reconciled with legacy ADR sources
- [ ] DOC-005 through DOC-020 drafted, reviewed and approved

**Next authoring target:** DOC-002 `UNIVERSAL_AGENT_HARNESS_PRD.md`, after review of DOC-001.

## v0.2.0 review status

DOC-002, DOC-003, DOC-005, DOC-006, DOC-007, DOC-010 and DOC-011 have proposed v0.2.0 updates. Other documents remain at draft v0.1.0; all require review before approval. See `reviews/ARCHITECTURE_BASELINE_V0_2_0.md` for change mapping, open decisions and release gates.


## 0.3.0 design review supplement

A new supplemental document, [`02-kernel/KERNEL_ARCHITECTURE_AND_BOUNDARIES.md`](02-kernel/KERNEL_ARCHITECTURE_AND_BOUNDARIES.md), defines proposed Universal Agent Kernel responsibility boundaries, dependency invariants, trust gates and acceptance tests. It is **not a 21st primary document**; the planned library remains 20 primary specifications plus cross-cutting/supporting records. Its proposed decisions require review and ADR reconciliation. No code, package scaffolding or examples are included.


## v0.4.0 documentation-only lifecycle finalization

DOC-005 was rewritten as a normative proposed state-machine specification with legal transitions, durable/ephemeral recovery, cancellation, approvals, tool-effect uncertainty and 18 acceptance scenarios. Seven related specifications received **clearly labeled reconciliation notes**, rather than silent full rewrites. See `reviews/DOC005_LIFECYCLE_RECONCILIATION_v0.4.0.md`. All designs remain unapproved and no code is included.


## v0.5.0 design milestone — DOC-006

DOC-006 Public API and Stable Contracts is design-complete for review with canonical `start`/`subscribe`/`resume` separation, event naming, access control and error taxonomy. DOC-005 states are unchanged. See `reviews/DOC006_PUBLIC_API_RECONCILIATION_v0.5.0.md`. Approval and implementation verification remain pending.


## DOC-007 milestone — v0.6.0 (2026-10-25)

DOC-007 now specifies journal transactions, fenced leases, checkpoint integrity, effect uncertainty, replay retention and acceptance tests DR-01..DR-24. DOC-005 and DOC-006 remain authoritative for lifecycle and public API; two public stream-contract choices and recovery transition approval remain open. See `reviews/DOC007_DURABLE_RECOVERY_RECONCILIATION_v0.6.0.md`. Design only; approval pending.


## v0.7.0 milestone — DOC-008

DOC-008 now owns the candidate normative context/message/provenance specification and 24 future acceptance scenarios. 13 related documents contain explicitly labeled reconciliation notes. No stable public schema is silently approved; DOC-006 sign-off remains required. See `reviews/DOC008_CONTEXT_RECONCILIATION_v0.7.0.md`. Remaining authoring target: DOC-009 extension and plugin system. Implementation remains on hold.

## Consolidated design release v0.8.0
The latest uploaded archive was missing DOC-018–020; proposed replacements were drafted under `05-delivery/`. This is not recovery of missing historical originals. See `adr/DECISION_REGISTER_v0.8.0.md`, `reviews/DESIGN_CONSOLIDATION_v0.8.0.md`, and `visualizations/VISUALIZATION_MASTER_PLAN.md`. Twenty editable Mermaid views exist, all design candidates. Formal approval and source implementation verification remain outstanding.
