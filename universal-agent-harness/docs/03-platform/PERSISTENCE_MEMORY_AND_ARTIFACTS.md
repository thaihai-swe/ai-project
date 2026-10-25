# Persistence, Memory and Artifacts

**Document ID:** DOC-013  
**Version:** 0.1.0  
**Status:** Draft for review — not approved  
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

## Source lineage and claim classification

- **Legacy source-derived:** The three files in `docs/legacy/` document the original pure-Python coroutine loop, provider separation, tool contracts, permissions, context pruning, persistence and planned domain applications. They remain preserved verbatim.
- **Proposed redesign:** Three-layer/three-package boundaries, refined durable execution, tenant-aware policy, provenance and capability composition are architectural recommendations pending explicit approval.
- **Not verified:** Repository source, test output, referenced prior implementation plan and the nineteen ADR files were not supplied. Statements about production readiness, actual completed features and performance are not independently validated.
- **External inspiration:** Pi's small agent core and Google Research Harness²'s evaluation/improvement ideas inform the direction, but exact third-party feature compatibility is not asserted here.

## Consolidation addendum — authoritative and derived storage (v0.8.0)
Run journal and checkpoints are authoritative in durable mode; context projections, long-term memory and external artifacts are derived or independently governed. Every artifact has stable ID, digest, owner/tenant scope, classification, provenance, retention policy and access checks. Never embed unbounded tool output in the message journal; references must resolve or report an explicit unavailable artifact state. Persisted conversation state does not confer permission to access content after a principal's authorization is revoked. Durable run continuation requires validated journal integrity and fenced exclusive ownership. Memory writes are non-authoritative suggestions unless separately approved.
**Negative tests:** orphan artifact, deleted evidence, wrong-tenant pointer, digest mismatch, retention expiry, restoration against revoked principal.
