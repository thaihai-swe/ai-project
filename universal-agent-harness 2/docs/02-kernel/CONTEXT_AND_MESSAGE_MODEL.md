# Context and Message Model

**Document ID:** DOC-008  
**Version:** 0.1.0  
**Status:** Draft for review — not approved  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Canonical versus wire representation

Store `AgentMessage` as an application-neutral, typed content-block structure including text, tool intentions/results, asset references, role, provenance and trust label. Provider adapters compile `LLMWireMessage` for their own APIs without destructively mutating the canonical record.

## 2. Context construction pipeline

Gather immutable system/developer policies; append current user instruction; select recent exchanges; select optional memories/evidence; insert permitted tool manifests; estimate budget; compact/prune only derived context; then serialize provider-specific wire format. Record a digest of the effective request for reproducibility.

## 3. Budget strategy

Allocate reserved response tokens and an explicit remaining budget; classify essential policies, current request and required tool round-trip messages as non-droppable. Prefer selection by relevance rather than only last-N turns. Summaries must preserve safety-critical instructions, unresolved tasks, tool outcomes and sources or disclose loss.

## 4. Source fingerprints

SHA-256 content digests support change detection and caching, but an unchanged document cannot be omitted from a stateless provider request unless accessible in the current effective context through a documented stateful mechanism. Store reference IDs and hashes; reinsert relevant sources when needed.

## 5. Prompt-cache design

Place stable system prompts and tool schemas early where supported. Treat provider-specific caching markers, cache lifetimes and eligible-prefix rules as adapter capabilities. Do not promise a 100% hit rate or assume that arbitrary schema changes preserve cache alignment.

## 6. External content isolation

Retrieved pages, search snippets, logs, README instructions and tool outputs are lower-trust data. Mark their origin and prevent them from silently becoming system instructions or new tool permissions. Context compaction may use summaries but raw evidence remains in the artifact store with access controls.

## 7. Tests

Provider fixture round-trip for tool-call/result linkage, oversized tool-output offload, missing-artifact handling, context overflow, summary corruption detection and stateless re-request source reinstatement.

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
