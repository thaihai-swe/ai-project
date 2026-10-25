# ADR-001 — Typed cursor-gap delivery

**Status:** Accepted for design baseline v1.0.0 (user-delegated architectural decision, 2026-10-25).  
**Scope:** Design only; no implementation or test results claimed.  
**Applies to:** DOC-006, DOC-007

## Decision

`subscribe()` returns a versioned `SubscriptionFrame` tagged union, including `EventFrame`, `CursorGapFrame`, `SnapshotFrame`, and `StreamEndFrame`. A cursor gap is explicit and never silently skipped. `resume()` is execution control, not event replay.

## Rationale

Prefer deterministic, inspectable contracts; fail-closed execution where a boundary can cause external effects; keep the universal kernel independent from domain frameworks.

## Rejected alternatives

- Silent permissive fallbacks that conceal missing context, policy, replay data, or provider features.
- Inferring external-effect success or duplicate safety from model reasoning.
- Binding the SDK to one provider, application domain, or deployment substrate.

## Consequences and required validation

Subscriber reconnect can recover via authorized snapshot plus next valid cursor; no duplicate execution.

Implementation compliance remains **unverified**. Future changes require a superseding ADR and cross-document reconciliation.
