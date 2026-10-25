# Tool Execution and Scheduling

**Document ID:** DOC-010  
**Version:** 0.2.0  
**Status:** Draft for review — not approved  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Tool execution lifecycle

Validate provider tool call -> parse canonical arguments -> validate strict schema -> evaluate resource/capability policy -> request approval if applicable -> journal intent -> acquire concurrency lease -> execute -> record final/uncertain outcome -> publish result. Preflight hooks may deny but cannot override policy.

## 2. Effect taxonomy

| Effect class | Examples | Default execution policy |
|---|---|---|
| Pure | deterministic formatting | parallel |
| Read external | document search, log query | parallel subject to rate, tenant and access policies |
| Local write | workspace edit | resource-scoped exclusive lock |
| External write | ticket update, payment, deploy | explicit idempotency and approval/reconcile strategy |
| Unknown | shell, arbitrary MCP action | conservative deny/approval and isolated executor |

## 3. Concurrency keys

Each tool produces one or more immutable concurrency keys from resolved resources, e.g. `file:/work/a.py`, `tenant:t1:ticket:42`. Locks must be acquired in deterministic order to avoid deadlocks. Cross-process write contention needs a backend lock/lease, not only `asyncio.Lock`.

## 4. Retries and uncertain effects

Transport retries are safe only for explicitly idempotent operations with consistent idempotency keys or a reconciliation endpoint. A timeout after dispatch does not prove that no effect occurred. Preserve attempt history and surface `UNCERTAIN` to the caller.

## 5. Argument repair policy

Parse strict JSON first; optionally allow transparent syntactic normalization (e.g. stripping accidental fences) for low-risk tools. Never re-interpret ambiguous arguments for elevated operations. Original bytes and normalized bytes must be auditable under data-retention policy.

## 6. Streaming and output controls

Tool progress events are structured, bounded and rate-limited. Large outputs are stored as scoped artifacts and surfaced by digest/link; model-visible excerpts are derived and labeled. The tool caller must verify artifact access before dereferencing a stored path.

## 7. Failure tests

Simulate timed-out external write, parallel exclusive lock, revoked permission after approval, handler crash, forged tool result, bad JSON, bounded output overflow and result ordering.

## 8. v0.2.0 dispatch invariants

The core owns ordering: canonicalize/validate -> resolve trusted resource -> check policy -> await approval when required -> for durable runs journal intent -> pass to executor -> persist confirmed/uncertain outcome -> emit completion. `before_tool_call` hooks may further restrict or transform non-authority fields only; after a transformation, schema validation and policy evaluation run again.

Handler descriptors declare effect class, resource scope resolver, declared concurrency keys, maximum execution time, and idempotency mode. Scheduler adapters MAY reorder independent calls but MUST NOT violate model-call result correlation, locks, policy fences, or checkpoint boundaries. A read-only classification does not exempt confidential retrieval from authorization.

External writes require stable idempotency keys or a reconciliation plan. Retry policy is determined by observable outcome plus tool metadata; a network timeout after dispatch is `UNCERTAIN`. Report cancellation of the local worker separately from remote side-effect completion. Tool progress is non-authoritative; only persisted result/status determines completion.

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

## Consolidation addendum — dispatch and concurrency (v0.8.0)
The kernel must validate schema, bind trusted principal/scope, authorize the requested effect, resolve approval, and only then dispatch. Tool effect descriptors must include `READ`, `WRITE`, `EXTERNAL_EFFECT`, or `UNKNOWN`, with resource/concurrency keys and retry safety classification. Unknown is treated as effectful. Parallelism is permitted only for compatible resource keys and policies; a read-only label is not itself proof of safety. A durable external effect requires committed intent before dispatch; after an ambiguous failure the outcome is `UNCERTAIN` and requires reconciliation or operator intervention. Tool output is untrusted data even if a tool implementation is trusted.
**Negative tests:** duplicate dispatch after crash, preflight mutated arguments, concurrent writes to same resource, approval reuse, misleading read-only tool, tool output prompt injection.
