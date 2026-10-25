# Universal Agent Harness — Product & Architecture Overview

**Document type:** Cross-cutting architecture overview (navigation document; not a replacement for DOC-001 to DOC-020)  
**Version:** 0.2.0-design-only  
**Status:** Proposed design; not approved or implemented  
**Date:** 2026-10-25

## 1. Product mission

Universal Agent Harness is a model-agnostic, composable execution foundation for AI applications requiring model calls, tool orchestration, context, security policy, optional persistent sessions, and structured observation. It is not itself a RAG product, coding assistant, or DevOps application. Those products compose capabilities around a common kernel.

## 2. Logical architecture

```mermaid
flowchart TB
    A[AI Applications: RAG / Coding / Research / DevOps / Workflow] --> K[Universal Agent Kernel: agent-harness-core]
    A --> S[Pluggable Platform Services: agent-harness-extensions]
    S --> K
    S --> I[Infrastructure Adapters: provider / storage / sandbox / connector implementations]
    I --> X[(External Systems)]
    E[Evaluation & Optimization: agent-harness-evals] -. conformance & experiments .-> K
    E -. conformance & experiments .-> S
    E -. integration tests .-> I
```

The diagram represents composition and interface dependency, **not** all runtime call directions. In runtime execution, the kernel calls injected interfaces; adapters depend on the interface contracts, and the kernel must not import the extensions/evals packages.

## 3. Core kernel (`agent-harness-core`)

The kernel owns:
- Agent loop and state machine; model/tool turn scheduling.
- Run identity, execution profiles, agent configuration, cancellation/steering.
- Provider request/stream contracts and capability negotiation.
- Tool registration/dispatch interfaces, typed validation and non-bypassable policy enforcement point.
- Typed per-run ordered event envelopes, lifecycle and error contracts.
- Core interfaces for context assembly, journals, tool effects and scoped identity.

The kernel must start with **zero domain tools** and no mandatory Git, shell, vector DB, Docker, or cloud dependencies.

## 4. Pluggable platform services (`agent-harness-extensions`)

Optional services include context assembly/compaction, durable journaling, long-term memory, artifacts and provenance, permission-decision policy engines, interactive approvals, capability catalogs, skills, MCP, subagents and orchestration services. Installation of an extension does not mean automatic initialization or privilege.

## 5. Infrastructure adapters

Concrete implementations of provider clients, SQLite/JSONL stores, sandboxed execution, object/file storage, MCP transports, databases, retrieval services and other APIs. They implement kernel or service contracts and expose their actual capabilities and limits. Process-group management is **not** a standalone security sandbox.

## 6. Evaluation (`agent-harness-evals`)

Separate testing and optimization product: deterministic mock model tests, event/API conformance, integration tests, adversarial security cases, resume/side-effect recovery scenarios, benchmarks, paired A/B studies and versioned configuration optimization inspired by Harness². The evaluation package is **not** a production dependency of core.

## 7. Main runtime flow

1. Host application constructs trusted identity, agent configuration, selected services, tool catalog and run policy.
2. Kernel creates a run (ephemeral by default; durable requires a journal), then requests bounded context from an injected context builder.
3. Kernel negotiates required provider capabilities and streams a normalized model response.
4. Model tool calls become **untrusted intents**, validated against schema and immutable trusted context.
5. Mandatory policy enforcement checks principal, resource, effect and grant; denial or missing authorization fails closed for sensitive/effectful operations.
6. For durable operation, journal the authorized effect intent before dispatch; executor applies defined idempotency/reconciliation semantics.
7. Tool result, structured failure, or uncertain outcome is recorded, exposed through typed events, and used for the next model step if policy permits.
8. Run ends as completed, cancelled, failed, suspended or an explicitly defined recovery state; remote event delivery may be at least once, with event-ID deduplication.

```mermaid
sequenceDiagram
    participant App as AI Application
    participant Core as Agent Kernel
    participant Context as Context Service
    participant LLM as Provider Adapter
    participant Policy as Policy Service
    participant Journal as Run Journal (durable)
    participant Tool as Tool/Executor
    App->>Core: run(input, trusted principal, config)
    Core->>Context: build bounded request
    Context-->>Core: canonical model request
    Core->>LLM: stream request
    LLM-->>Core: text or tool intent
    Core->>Policy: authorize scoped intent
    Policy-->>Core: allow / deny / approval
    opt durable and approved
      Core->>Journal: commit intent
    end
    opt approved
      Core->>Tool: dispatch
      Tool-->>Core: result or uncertain effect
    end
    opt durable
      Core->>Journal: persist outcome/events
    end
    Core-->>App: typed run events
```

## 8. Developer-owned application examples

| Application | Optional composition | Shared kernel benefit |
|---|---|---|
| RAG | Retrieval, reranking, provenance, citation checks, tenant-aware data access | Same run/tool/event lifecycle without shell or Git |
| Coding | Filesystem, Git, search, test runner, sandbox, diff artifacts | Bounded inspect/edit/test loop and cancellation |
| Research | Web/browser tools, evidence, artifacts, limited delegation | Reproducible multi-step investigation |
| DevOps/SRE | Telemetry, runbooks, approvals, locked-down execution | Permissioned diagnostic/remediation steps |
| Enterprise workflow | External business APIs, approval, durable journal, reconciler | Recoverable effectful work with auditable state |

## 9. Key design invariants

1. Kernel has no direct import dependency on extensions or evals.
2. Applications configure the tools/services they need; no mandatory coding-specific tool set.
3. Provider-generated or retrieved content is untrusted and never grants authority.
4. Policy enforcement is performed by core, backed by a restrictive default or injected policy decision service.
5. Durable runs require storage and explicit crash/replay handling; do not assert exactly-once external effects.
6. Run history is authoritative; compiled or compacted model context is derived and not a replacement for it.
7. Provider features are negotiated and unsupported required features fail explicitly.
8. Public event and API schema contracts are versioned and tested.
9. Evaluation/optimization proposals must not autonomously weaken security policy or change production configuration without governance.

## 10. Open decisions before approval

- Approve the proposed ephemeral/durable default and journal contract.
- Settle the complete public API including optional run handles, recovery API and cancellation guarantees.
- Approve builtin policy defaults, trust/tenant resolution and approval rules.
- Specify journal and tool-effect state ordering and uncertainty reconciliation.
- Finalize event schema versions, compatibility and migration policy.
- Reconcile legacy 19 ADRs and inspect actual implementation before asserting achieved functionality.

## 11. Documentation map

- DOC-001–004: product vision, PRD, architecture, ADRs.
- DOC-005–008: kernel behavior, APIs, run states, context.
- DOC-009–014: extensions, tool scheduling, security, sandboxes, persistence, skills/MCP/subagents.
- DOC-015–017: evaluation, operations, application integration.
- DOC-018–020: roadmap, implementation plan (documentation only), release compatibility.

Refer to `DOCUMENTATION_MASTER_INDEX.md` for the exact filenames. `docs/legacy/` preserves the three original user-provided design specifications; `docs/reviews/` records findings and the v0.2.0 proposed baseline.

## 12. Documentation-only scope

This archive deliberately excludes empty `examples/` and `packages/` scaffolding. Future package names above are architectural targets only. No runnable SDK, package code, tests or deployment artifacts are being delivered in this phase.


## 0.3.0 kernel boundary review supplement

See [`02-kernel/KERNEL_ARCHITECTURE_AND_BOUNDARIES.md`](02-kernel/KERNEL_ARCHITECTURE_AND_BOUNDARIES.md) for the kernel ownership matrix, exclusion list, dependency direction, execution boundaries, acceptance criteria, and open decisions. The overall three-layer architecture is unchanged; the supplement is a **draft**, not an approved implementation baseline.
