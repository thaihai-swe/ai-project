# ADR-008 — Evidence provenance and untrusted input

**Status:** Accepted for design baseline v1.0.0 (user-delegated architectural decision, 2026-10-25).  
**Scope:** Design only; no implementation or test results claimed.  
**Applies to:** DOC-008, DOC-011, DOC-013, DOC-017

## Decision

Retrieved text, tool output, logs, skill files and remote resources remain lower-trust data. Origin, trust, tenant, source locator, digest and classification are preserved through context projection and compaction. Evidence never silently becomes system instruction; cross-tenant evidence rejected before model visibility.

## Rationale

Prefer deterministic, inspectable contracts; fail-closed execution where a boundary can cause external effects; keep the universal kernel independent from domain frameworks.

## Rejected alternatives

- Silent permissive fallbacks that conceal missing context, policy, replay data, or provider features.
- Inferring external-effect success or duplicate safety from model reasoning.
- Binding the SDK to one provider, application domain, or deployment substrate.

## Consequences and required validation

Prompt-injection and cross-tenant leak tests mandatory.

Implementation compliance remains **unverified**. Future changes require a superseding ADR and cross-document reconciliation.
