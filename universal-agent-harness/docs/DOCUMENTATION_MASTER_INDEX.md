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
2. **Pluggable Platform Services** — persistence, context, security/policy, sandbox coordination, skills, MCP, memory, artifacts, evaluation integration.
3. **Infrastructure Adapters** — concrete provider transports, durable stores, isolated executors, external service integrations, with dependencies pointing inward toward contracts.

The proposed distributable Python packages are `agent-harness-core`, `agent-harness-extensions`, and `agent-harness-evals`. `agent-harness-core` MUST NOT import the other two. Infrastructure adapters live inside extensions or separately installable add-ons; they are **not** a mandatory fourth distribution. External applications compose capabilities, rather than modifying the kernel.

## 2. Document catalog (20 specification documents; drafted, awaiting approval)

| ID | Stage | File | Scope | Status |
|---|---|---|---|---|
| DOC-001 | Foundation | `01-foundation/PRODUCT_VISION_AND_SCOPE.md` | Vision, target users, use cases, boundaries, non-goals, success | Draft created |
| DOC-002 | Foundation | `01-foundation/UNIVERSAL_AGENT_HARNESS_PRD.md` | Normative functional/non-functional requirements and acceptance | Draft — awaiting approval |
| DOC-003 | Foundation | `01-foundation/SYSTEM_ARCHITECTURE.md` | Layers, dependencies, diagrams, ownership | Draft — awaiting approval |
| DOC-004 | Foundation | `01-foundation/ARCHITECTURE_DECISIONS.md` | ADR governance and decision index | Draft — awaiting approval |
| DOC-005 | Kernel | `02-kernel/KERNEL_DESIGN.md` | Loop and lifecycle state machine | Design-complete draft v0.4.0; awaiting approval |
| DOC-006 | Kernel | `02-kernel/PUBLIC_API_AND_CONTRACTS.md` | Public interfaces and compatibility | Design-complete draft v0.5.0; awaiting approval |
| DOC-007 | Kernel | `02-kernel/RUN_STATE_AND_EVENT_MODEL.md` | Run/session state, checkpoint and event semantics | Design-complete draft v0.6.0; awaiting approval |
| DOC-008 | Kernel | `02-kernel/CONTEXT_AND_MESSAGE_MODEL.md` | Message transformations and context budgets | Design-complete draft v0.7.0; awaiting approval |
| DOC-009 | Platform | `03-platform/EXTENSION_AND_PLUGIN_SYSTEM.md` | Composition, discovery, lifecycle, dependency handling | Draft — awaiting approval |
| DOC-010 | Platform | `03-platform/TOOL_EXECUTION_AND_SCHEDULING.md` | Dispatch, concurrency, effects, retries, idempotency | Draft — awaiting approval |
| DOC-011 | Platform | `03-platform/SECURITY_AND_GOVERNANCE.md` | Identity, authorization, isolation and trust boundaries | Draft — awaiting approval |
| DOC-012 | Platform | `03-platform/SANDBOX_AND_INFRASTRUCTURE_ADAPTERS.md` | Process and container execution, transports, stores | Draft — awaiting approval |
| DOC-013 | Platform | `03-platform/PERSISTENCE_MEMORY_AND_ARTIFACTS.md` | Storage, durable memory, artifacts and provenance | Draft — awaiting approval |
| DOC-014 | Platform | `03-platform/SKILLS_AND_MCP.md` | Optional skills and MCP integration | Draft — awaiting approval |
| DOC-015 | Quality | `04-quality/EVALUATION_AND_TEST_STRATEGY.md` | Unit/integration/security evals and A/B tests | Draft — awaiting approval |
| DOC-016 | Quality | `04-quality/OBSERVABILITY_AND_OPERATIONS.md` | Telemetry, supportability, resource limits, recovery | Draft — awaiting approval |
| DOC-017 | Quality | `04-quality/APPLICATION_INTEGRATION_GUIDE.md` | RAG, coding, workflow and SRE application composition | Draft — awaiting approval |
| DOC-018 | Delivery | `05-delivery/IMPLEMENTATION_ROADMAP.md` | Sequenced milestones and dependencies | Draft — awaiting approval |
| DOC-019 | Delivery | `05-delivery/IMPLEMENTATION_PLAN.md` | Implementable slices, tests and completion criteria | Draft — awaiting approval |
| DOC-020 | Delivery | `05-delivery/RELEASE_AND_COMPATIBILITY_POLICY.md` | Versioning, migrations and compatibility | Draft — awaiting approval |

All paths in the catalog are relative to `docs/`. **All DOC-001–020 files exist as drafts/design baselines; none is declared formally approved or implemented merely by inclusion.**

## 3. Authorship and review sequence

Review the existing documents in dependency order and update normative definitions in place. All DOC-001–020 documents currently exist; their presence does not constitute approval or working implementation. For each document:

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
- Allow zero mandatory domain tools; developer applications choose capabilities.
- Distinguish OS process management from security isolation.
- Separate authoritative event/run history from model context and long-term memory.
- Treat external content as untrusted and preserve retrieval/artifact provenance.
- Enforce permissions outside of prompts, including tenant/resource scope.
- Support durable, auditable execution with explicit side-effect retry policies.
- Prefer first-principles Python orchestration rather than a required high-level agent framework. Revisit blanket dependency prohibitions with documented rationale.
- Keep evals independent of production runtime and publish measurements with reproducible methodology.


**Scope decision:** ADR-014 removes built-in subagent/delegation orchestration. FR-013 and EXT-003 are retired identifiers. VIS-016 was removed; its identifier is intentionally not reassigned.
