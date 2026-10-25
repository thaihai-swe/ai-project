# ADR-006 — Fail-closed policy enforcement

**Status:** Accepted for design baseline v1.0.0 (user-delegated architectural decision, 2026-10-25).  
**Scope:** Design only; no implementation or test results claimed.  
**Applies to:** DOC-003, DOC-005, DOC-006, DOC-011

## Decision

The kernel always enforces a typed tool authorization decision using trusted principal, tenant, resource, scope, action, classification and run context. No default-allow for missing policy service, failed checks, untrusted tool changes or expired approvals. A deliberate no-tools conversational run may have an explicit inert policy. Mode labels never override resource policy.

## Rationale

Prefer deterministic, inspectable contracts; fail-closed execution where a boundary can cause external effects; keep the universal kernel independent from domain frameworks.

## Rejected alternatives

- Silent permissive fallbacks that conceal missing context, policy, replay data, or provider features.
- Inferring external-effect success or duplicate safety from model reasoning.
- Binding the SDK to one provider, application domain, or deployment substrate.

## Consequences and required validation

Unauthorized tools cannot dispatch even with a permissive prompt or plugin.

Implementation compliance remains **unverified**. Future changes require a superseding ADR and cross-document reconciliation.
