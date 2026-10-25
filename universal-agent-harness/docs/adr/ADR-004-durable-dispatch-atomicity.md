# ADR-004 — Durable dispatch atomicity

**Status:** Accepted for design baseline v1.0.0 (user-delegated architectural decision, 2026-10-25).  
**Scope:** Design only; no implementation or test results claimed.  
**Applies to:** DOC-005, DOC-007, DOC-008, DOC-010

## Decision

Before a durable model call, atomically commit run/version, fenced owner epoch, immutable context projection manifest, model attempt ID, dispatch intent and outbox notification. Before effectful tool invocation, atomically record the authorized intent and idempotency key if available. Network effects cannot share the SQLite transaction; subsequent outcome is journaled separately.

## Rationale

Prefer deterministic, inspectable contracts; fail-closed execution where a boundary can cause external effects; keep the universal kernel independent from domain frameworks.

## Rejected alternatives

- Silent permissive fallbacks that conceal missing context, policy, replay data, or provider features.
- Inferring external-effect success or duplicate safety from model reasoning.
- Binding the SDK to one provider, application domain, or deployment substrate.

## Consequences and required validation

Crash tests distinguish never-dispatched, safely retryable, and uncertain external effects.

Implementation compliance remains **unverified**. Future changes require a superseding ADR and cross-document reconciliation.
