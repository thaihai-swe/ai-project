# Persistence, Memory and Artifacts

**Document ID:** DOC-013  
**Version:** 0.1.0  
**Status:** Design baseline — implementation pending  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Four distinct data products

(1) Authoritative append-only run event log; (2) checkpointed materialized session/run state; (3) derived model working context; (4) optional cross-session long-term memory. Artifacts store large tool outputs and evidence separately. None is a synonym for the others.

## 2. Storage interfaces

`EventStore.append(run_id, expected_sequence, events)` must use compare-and-swap or transactional append. `CheckpointStore` records schema-versioned recovery snapshots. `ArtifactStore` returns opaque tenant-scoped artifact IDs/digests rather than unrestricted host paths. `MemoryStore` is optional and requires explicit retention/consent policy.

## 3. SQLite and JSONL

SQLite WAL is appropriate as a local durable backend with migrations and transaction semantics; readers/writers still require correct busy/lock handling. JSONL is useful for portable append-only inspection but does not by itself supply leases or atomic multi-record commit. Choose an authoritative backend per run or define exactly how dual-writing failures reconcile.

## 4. Artifact provenance

Each stored artifact records origin tool/source, source URI or document ID where permitted, content hash, tenant, classification, schema, timestamp and retention. Model-visible snippets link back to a permitted artifact version; citations can then be verified by application-level processors.

## 5. Memory privacy and prompt injection

Distinguish user-managed preferences from derived summaries; allow deletion/redaction workflows and source provenance. Retrieved memory is treated as lower-trust context and cannot supply tool authority.

## 6. Retention and recovery

Document tier-specific TTL, export, deletion, encryption key rotation and backup/restore procedures. Replay works even after derived summaries are rebuilt; restoring backups must not create duplicate already-dispatched external actions.

## 7. Tests

Schema migration and rollback, concurrent append conflict, truncated JSONL, lost dual-write event, inaccessible artifact link, cross-tenant fetch, retention expiry, large tool output, checkpoint rehydrate and memory deletion.

## Additional operational invariants

Run journal and checkpoints are authoritative in durable mode; context projections, long-term memory and external artifacts are derived or independently governed. Every artifact has stable ID, digest, owner/tenant scope, classification, provenance, retention policy and access checks. Never embed unbounded tool output in the message journal; references must resolve or report an explicit unavailable artifact state. Persisted conversation state does not confer permission to access content after a principal's authorization is revoked. Durable run continuation requires validated journal integrity and fenced exclusive ownership. Memory writes are non-authoritative suggestions unless separately approved.
**Negative tests:** orphan artifact, deleted evidence, wrong-tenant pointer, digest mismatch, retention expiry, restoration against revoked principal.

## Unified configurable memory service

There is exactly one optional Memory Service with typed access, scoped backend adapters and selectable modes: disabled, session-scoped, persistent or external provider. Inheritance and overrides use the standard capability configuration resolution rules. Retention, deletion, classification, tenant permissions and provenance remain enforceable constraints.

Disabling memory must not erase live conversation history, authoritative run events or checkpoints. Session history, journal state, model-visible context, long-term memory and artifact storage remain separate data products. Memory writes are untrusted data until validated, never implicit permissions. Persist only safe memory configuration references and redacted provenance; encryption, TTL and principal scoping apply to every backend. Backends must pass the same Memory Service conformance tests.



## Data lifecycle and retention contract (UAH-DATA-01)

Specify retention controls separately for (1) event journal/checkpoints, (2) canonical messages and projections, (3) artifacts, (4) optional semantic memory and (5) operational logs/traces. Each adapter MUST declare tenant scoping, who may request deletion, default retention or explicit absence of default, encryption responsibilities, redaction, legal-hold limitations when supplied by the host, and partial-deletion failure reporting. Never imply a successful delete across independent stores when one store fails. Immutable event integrity and regulatory deletion can conflict: document supported crypto-erasure, tombstone or lifecycle strategy per adapter, without silently rewriting authoritative journal history. Developers control policy and legal obligations; the library surfaces enforceable mechanisms and diagnostics.


## Initial durable deployment constraint (UAH-ENH-05)

The first supported durable deployment topology is one host/process ownership domain with SQLite WAL persistence, not a distributed worker scheduler. Specify journal transaction boundaries, checkpoint/public event atomicity, lease fencing and token validation, restart cursor semantics, adapter/schema compatibility, and explicit `UNKNOWN_EFFECT` reconciliation after uncertain external side effects. Never claim exactly-once completion of a remote side effect without external idempotency/reconciliation guarantees. A multi-host backend is a separately reviewed future extension, not implied by the baseline.
