# Universal Agent Harness — Product Requirements

**Document ID:** DOC-002  
**Version:** 0.2.0  
**Status:** Draft for review — not approved  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Product scope

The product provides an application-independent runtime kernel, optional composable platform services and concrete infrastructure adapters. It does not implement a full RAG pipeline, coding IDE, SRE controller, or hosted control plane. Core MUST load without a Docker daemon, vector database, Git installation, or MCP server.

## 2. Roles and application modes

Consumers include application developers, platform maintainers, security reviewers and evaluation engineers. Application profiles MAY configure bounded-answer (RAG), iterative tool-use (coding), and approval-driven durable workflows. One application MUST NOT mutate global configuration seen by another concurrently executing run.

## 3. Normative functional requirements

| ID | Priority | Requirement | Verification |
|---|---|---|---|
| FR-001 | P0 | Start a run and stream typed ordered events through a stable SDK API | Mock-provider golden event trace |
| FR-002 | P0 | Normalize provider replies without discarding native features | Adapter contract tests |
| FR-003 | P0 | Validate tool name and arguments against strict typed schemas | Rejection tests |
| FR-004 | P0 | Execute zero-domain-tool applications | RAG smoke test without shell/git |
| FR-005 | P0 | Propagate cancellation into active provider and tool calls | Cancellation race tests |
| FR-006 | P0 | Decide tool access via policy with principal, scope and resource context | Cross-tenant denial tests |
| FR-007 | P0 | Record tool intent and outcomes for recoverable execution | Crash/restart test |
| FR-008 | P0 | Require explicit idempotency/reconciliation for uncertain side effects | Simulated lost acknowledgement |
| FR-009 | P1 | Plug in persistence, artifacts and context strategies | Alternate adapter fixture |
| FR-010 | P1 | Discover and mount optional tools and skills with bounded schemas | Load/unload tests |
| FR-011 | P1 | Store provenance for external evidence and outputs | Grounded RAG fixture |
| FR-012 | P1 | Expose typed approval wait/resume flow | Browserless approval integration |
| FR-013 | P1 | Support isolated child runs with inherited least-privilege authority | Delegation tests |
| FR-014 | P1 | Expose structured metrics and event correlation | Trace assertion |
| FR-015 | P2 | Compare configuration variants on paired deterministic tasks | Offline eval runner |

## 4. Non-functional requirements

| ID | Target (proposed; validate empirically) | How measured |
|---|---|---|
| NFR-001 | 100% kernel tests run without paid provider credentials | CI offline job |
| NFR-002 | Zero imports from extensions/evals within core | Static import guard |
| NFR-003 | No known cross-tenant tool or artifact access on adversarial suite | Security gate |
| NFR-004 | Every run has one terminal or intentionally suspended status | State invariant |
| NFR-005 | No duplicate automatically retried unsafe external effects | Fault-injection suite |
| NFR-006 | Published latency, token and cost benchmarks declare workload/model/provider | Benchmark report |
| NFR-007 | Public contract changes follow compatibility policy | Contract snapshot checks |
| NFR-008 | Secrets do not appear in normal event/log/artifact summaries | Redaction assertions |

## 5. Out of scope

A mandatory distributed scheduler, built-in document embedding pipeline, Git-hosting platform, proprietary UI, unrestricted OS-level execution and guarantees that an LLM never hallucinates are out of scope. Domain packages MAY supply these via integration.

## 6. Release acceptance

A candidate release is acceptable only when minimal, RAG, coding and workflow demonstration applications share the unmodified core; approval and cancellation race suites pass; side-effect replay is explicitly reconciled; dependency and public API checks pass; and benchmark evidence is attached.

## 7. Original PRD migration

The legacy PRD v1.2.0 reports engine/tool contracts as completed and dynamic-tool features as deferred. Those claims remain **reported by the source**, not independently verified. Retain FEAT-01–FEAT-12 historical identifiers in a traceability ledger; do not claim the original 89% token savings, 97.5% tool accuracy, or 100% cache hits as guaranteed NFRs.

## 8. Baseline v0.2.0 normative clarifications (proposed)

| ID | Priority | Normative requirement | Verification |
|---|---|---|---|
| FR-016 | P0 | Each run MUST select `ephemeral` or `durable`; ephemeral runs MUST NOT advertise restart/resume guarantees. | Profile construction and crash tests |
| FR-017 | P0 | Durable runs MUST have a configured journal, stable run identity, versioned checkpoints and recovery policy before execution begins. | Reboot injection matrix |
| FR-018 | P0 | The kernel MUST invoke an authorization gate before every tool dispatch; unavailable policy MUST fail closed for effectful or sensitive tools. | Missing policy and exception tests |
| FR-019 | P0 | Run-scoped principal and tenant claims MUST derive from trusted caller context, never provider or tool arguments. | Spoofed-principal tests |
| FR-020 | P0 | Each tool declares effect category, required scopes, resource identity, concurrency policy and retry characteristics. Unknown effects require conservative policy. | Descriptor schema checks |
| FR-021 | P0 | Non-idempotent external effects with uncertain completion MUST be quarantined for reconciliation and MUST NOT auto-retry. | Lost-ack fault injection |
| FR-022 | P0 | Required provider features MUST be negotiated and rejected with typed errors when unsupported; optional fallbacks MUST be explicit and observable. | Adapter matrix |
| FR-023 | P0 | Cancellation MUST distinguish request, acceptance and terminal outcome; approval waits MUST expire or suspend with visible state. | Race fixtures |
| FR-024 | P1 | Event consumers MUST deduplicate by stable event ID; durable event reads MUST support sequence cursors. | Replay tests |
| FR-025 | P1 | Retrieval/artifact adapters MUST enforce tenant-scoped access and include provenance/trust labels. | Cross-tenant fixture |

### Execution profile release contract

- **Ephemeral:** In-memory execution and history; best-effort cancellation; no process-crash recovery or event replay promise. Can run with a built-in restrictive policy. Explicit trusted-host opt-in is required for any effectful tool authorization.
- **Durable:** Injected `RunJournal` with committed intent/outcome/checkpoint ordering. `resume` is available only where run state is recoverable and the requested identity is authorized. Unknown external effects are surfaced as uncertain, not silently reissued.
- Both profiles keep authorization in the kernel's execution path. A read-only tool may still require policy because access to confidential information is a security effect.

### Historical feature migration (claims from legacy PRD, not implementation verification)

| Legacy ID | Original feature | New contract area | Evidence status |
|---|---|---|---|
| FEAT-01 | Async loop | DOC-005 / FR-001 | Legacy reports done; unverified |
| FEAT-02 | Typed event stream | DOC-006/007 / FR-001 | Legacy reports done; unverified |
| FEAT-03 | Dual-message DAG | DOC-008 / FR-002 | Legacy reports done; unverified |
| FEAT-04 | Steering channel | DOC-005 / FR-005 | Legacy reports done; unverified |
| FEAT-05 | Cancellation | DOC-005/007 / FR-005/023 | Legacy reports done; new race contract pending |
| FEAT-06 | Pydantic tools | DOC-006/010 / FR-003 | Legacy reports done; unverified |
| FEAT-07 | JSON repair | DOC-010 / FR-003 | Legacy reports done; tightened security |
| FEAT-08 | Two-tier disclosure | DOC-009 / FR-010 | Legacy reports deferred |
| FEAT-09 | `tool_search` | DOC-009 / FR-010 | Legacy reports deferred |
| FEAT-10 | Schema diff/eviction | DOC-009 / FR-010 | Legacy reports deferred |
| FEAT-11 | Tool concurrency barrier | DOC-010 / FR-020 | Legacy reports partial/done; unverified |
| FEAT-12 | Mock provider | DOC-015 / NFR-001 | Legacy reports done; unverified |

## Source lineage and claim classification

- **Legacy source-derived:** The three files in `docs/legacy/` document the original pure-Python coroutine loop, provider separation, tool contracts, permissions, context pruning, persistence and planned domain applications. They remain preserved verbatim.
- **Proposed redesign:** Three-layer/three-package boundaries, refined durable execution, tenant-aware policy, provenance and capability composition are architectural recommendations pending explicit approval.
- **Not verified:** Repository source, test output, referenced prior implementation plan and the nineteen ADR files were not supplied. Statements about production readiness, actual completed features and performance are not independently validated.
- **External inspiration:** Pi's small agent core and Google Research Harness²'s evaluation/improvement ideas inform the direction, but exact third-party feature compatibility is not asserted here.

## Review and approval checklist

- [ ] Product owner confirms scope and terminology.
- [ ] Security reviewer checks privileges, data handling and failure modes where relevant.
- [ ] API owner checks consistency with DOC-006 and other cross-references.
- [ ] Engineering owner supplies tests or implementation evidence for claims of completion.
- [ ] Document status changed to Approved only after explicit review.
