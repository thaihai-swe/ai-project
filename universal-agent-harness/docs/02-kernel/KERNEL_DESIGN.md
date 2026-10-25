# Universal Agent Kernel — Behavioral Design

**Document ID:** DOC-005  
**Version:** 0.2.0  
**Status:** Draft for review — not approved  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Execution responsibilities

One in-process `asyncio` run owns its model-step loop, active requests, tool-intent batch and cancellation scope. User messages and steer instructions enter via controlled ingress. The scheduler must not itself know about Git, shell, vector search or external auth providers.

## 2. Run state machine

```mermaid
stateDiagram-v2
 [*] --> CREATED
 CREATED --> PREPARING
 PREPARING --> MODEL_STREAMING
 MODEL_STREAMING --> TOOL_PREFLIGHT: tool intents
 MODEL_STREAMING --> COMPLETED: final response
 TOOL_PREFLIGHT --> WAITING_APPROVAL: gated
 TOOL_PREFLIGHT --> EXECUTING: permitted
 WAITING_APPROVAL --> EXECUTING: approved
 WAITING_APPROVAL --> SUSPENDED: checkpoint
 EXECUTING --> CHECKPOINTING
 CHECKPOINTING --> PREPARING: continue
 CHECKPOINTING --> COMPLETED: stop
 MODEL_STREAMING --> CANCELLING: abort
 EXECUTING --> CANCELLING: abort
 CANCELLING --> CANCELLED
 PREPARING --> FAILED: unrecoverable error
 MODEL_STREAMING --> FAILED: unrecoverable error
 SUSPENDED --> PREPARING: resumed
```
`WAITING_APPROVAL` may be in-memory or durable `SUSPENDED` if the service survives process restart.

## 3. Lifecycle contracts

`prepare_request` assembles the effective context; `before_tool_call` provides guard/advice but cannot bypass final policy; `after_tool_call` handles result metadata/redaction; `finish_turn` decides next model step. Hooks run with time budgets and typed errors. All policy decisions happen on finalized canonical tool arguments.

## 4. Steering and cancellation

Steering is queued, ordered and inserted at the next model-step boundary, never by mutation of an active provider request. Cancellation signals propagate to all active tasks, interrupt provider streams and request executor termination; non-cooperative adapters produce a terminal cancellation error with remediation metadata. Terminal events must not imply tool rollback.

## 5. Parallel tool batches

Tools can be parallel only when effect metadata and resource concurrency locks allow it. Multiple mutations are not automatically safe merely because file paths differ; shared external resources or transaction constraints override the default. Tool result order follows call order in the authoritative journal while finish times are recorded separately.

## 6. Termination semantics

Do not mislabel `max_steps` or budget-exhausted runs as successful. Define `COMPLETED`, `FAILED`, `CANCELLED`, `SUSPENDED`, `BUDGET_EXCEEDED`, and `REQUIRES_RECONCILIATION`; a consumer may choose UX mapping, but may not falsify the underlying reason.

## 7. Tests

Golden transitions for no-tool response, multiple tools, denied tools, approval/resume, provider timeout, steering queue, cancellation during streaming, cancellation during tool execution, and interruption between journal intent/outcome writes. Exercise each with fake clocks where needed.

## 8. v0.2.0 state machine refinement

**State sequence:** `CREATED -> PREPARING -> MODEL_RUNNING -> TOOL_PREFLIGHT -> (WAITING_APPROVAL | TOOL_DISPATCHING) -> TOOL_SETTLING -> PREPARING`; permitted exits are `SUCCEEDED`, `FAILED`, `CANCELLED` or `SUSPENDED`. `RECOVERING` is entered only for durable runs. `CANCEL_REQUESTED` is a flag/transition, not a guarantee that side effects have stopped.

| Situation | Required handling |
|---|---|
| Cancel during model streaming | Stop transport; discard incomplete tool arguments; finish cancelled |
| Cancel before tool dispatch | Block dispatch, close uncommitted intent, finish cancelled |
| Cancel after external dispatch | Request stop; if effect status unknown, persist `UNCERTAIN` and suspend for reconciliation rather than claim rollback |
| Approval expires | Persist expiry; deny request and transition to suspended/failed according to configured run policy |
| Worker loses stream subscriber | Continue or cancel per caller-owned disconnect policy; disconnection is not necessarily run cancellation |
| Finish event publication fails | Durable journal remains source of truth; subscriber may replay |

Model steps and tool calls are separate counters. Hooks cannot bypass authorization, rewrite trusted identity, or declare an unresolved external write successful. Child runs have separate run IDs and constrained delegation scopes. Core preflight selects permissible execution; extension backends manage placement and resource scheduling.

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


## Kernel boundary alignment (0.3.0 proposed supplement)

Read [KERNEL_ARCHITECTURE_AND_BOUNDARIES.md](KERNEL_ARCHITECTURE_AND_BOUNDARIES.md) for authoritative **proposed** component ownership and exclusions. This document remains the owner of lifecycle transitions; detailed public signatures remain in DOC-006. Do not treat this cross-reference as approval or proof of implementation.
