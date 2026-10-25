# ADR-005 — Unknown effects never blindly retried

**Status:** Accepted for design baseline v1.0.0 (user-delegated architectural decision, 2026-10-25).  
**Scope:** Design only; no implementation or test results claimed.  
**Applies to:** DOC-007, DOC-010, DOC-011

## Decision

Effect metadata includes `READ_ONLY`, `IDEMPOTENT_WRITE`, `NON_IDEMPOTENT_WRITE`, `UNKNOWN`. Unknown and non-idempotent interrupted attempts become `UNCERTAIN` and are suspended for connector-backed reconciliation or operator handling. A model assertion is not proof.

## Rationale

Prefer deterministic, inspectable contracts; fail-closed execution where a boundary can cause external effects; keep the universal kernel independent from domain frameworks.

## Rejected alternatives

- Silent permissive fallbacks that conceal missing context, policy, replay data, or provider features.
- Inferring external-effect success or duplicate safety from model reasoning.
- Binding the SDK to one provider, application domain, or deployment substrate.

## Consequences and required validation

Duplicate-effect prevention tested using crash-after-send fixtures.

Implementation compliance remains **unverified**. Future changes require a superseding ADR and cross-document reconciliation.
