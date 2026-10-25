# ADR-002 — Two event channels

**Status:** Accepted for design baseline v1.0.0 (user-delegated architectural decision, 2026-10-25).  
**Scope:** Design only; no implementation or test results claimed.  
**Applies to:** DOC-005, DOC-006, DOC-007, DOC-016

## Decision

Only authoritative lifecycle, commands, approval decisions, tool intents/outcomes, checkpoints, and completed model responses enter the durable journal. Token deltas and tool progress are transient stream frames by default. Optional recordings are separately classified, consented, retention-governed, and never authoritative.

## Rationale

Prefer deterministic, inspectable contracts; fail-closed execution where a boundary can cause external effects; keep the universal kernel independent from domain frameworks.

## Rejected alternatives

- Silent permissive fallbacks that conceal missing context, policy, replay data, or provider features.
- Inferring external-effect success or duplicate safety from model reasoning.
- Binding the SDK to one provider, application domain, or deployment substrate.

## Consequences and required validation

Replay must not pretend to reconstruct unpersisted token deltas.

Implementation compliance remains **unverified**. Future changes require a superseding ADR and cross-document reconciliation.
