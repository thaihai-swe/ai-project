# ADR-003 — Canonical message schema version 1

**Status:** Accepted for design baseline v1.0.0 (user-delegated architectural decision, 2026-10-25).  
**Scope:** Design only; no implementation or test results claimed.  
**Applies to:** DOC-006, DOC-008, DOC-013

## Decision

Adopt a versioned immutable `AgentMessage` with `schema_version`, `message_id`, `session_id`, `run_id` (nullable for imported history), `role`, ordered `blocks`, `created_at`, `origin`, `trust_label`, and `provenance_refs`. `MessageBlock` is a tagged union: `text`, `image_ref`, `audio_ref`, `document_ref`, `tool_call`, `tool_result`, `evidence_ref`. Each variant has required discriminator and content or immutable artifact reference. `EvidenceRef` contains stable source ID, immutable locator, content digest, tenant scope, trust label and retrieval timestamp. `ContextProjection` contains projection ID, model attempt ID, selected message IDs, transformations, resolved tool schema versions, token estimate, digest and provider capability snapshot. PII and secrets remain out of model-visible metadata unless explicitly authorized.

## Rationale

Prefer deterministic, inspectable contracts; fail-closed execution where a boundary can cause external effects; keep the universal kernel independent from domain frameworks.

## Rejected alternatives

- Silent permissive fallbacks that conceal missing context, policy, replay data, or provider features.
- Inferring external-effect success or duplicate safety from model reasoning.
- Binding the SDK to one provider, application domain, or deployment substrate.

## Consequences and required validation

Providers must reject unsupported content types or apply an explicitly authorized, audited transformation.

Implementation compliance remains **unverified**. Future changes require a superseding ADR and cross-document reconciliation.
