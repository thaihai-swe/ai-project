# ADR-009 — Independent compatibility versions

**Status:** Accepted for design baseline v1.0.0 (user-delegated architectural decision, 2026-10-25).  
**Scope:** Design only; no implementation or test results claimed.  
**Applies to:** DOC-006, DOC-007, DOC-008, DOC-020

## Decision

Maintain independent semantic versions for Python SDK API, event wire schema, message/content schemas and persisted journal schema. Unknown major versions fail explicitly. Breaking changes require migration specifications, fixtures and rollback guidance; additive fields must be ignorable where permitted.

## Rationale

Prefer deterministic, inspectable contracts; fail-closed execution where a boundary can cause external effects; keep the universal kernel independent from domain frameworks.

## Rejected alternatives

- Silent permissive fallbacks that conceal missing context, policy, replay data, or provider features.
- Inferring external-effect success or duplicate safety from model reasoning.
- Binding the SDK to one provider, application domain, or deployment substrate.

## Consequences and required validation

N-1 compatibility and migration simulations are release gates.

Implementation compliance remains **unverified**. Future changes require a superseding ADR and cross-document reconciliation.
