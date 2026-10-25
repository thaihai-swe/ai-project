# ADR-010 — Explicit plugin capability lifecycle

**Status:** Accepted for design baseline v1.0.0 (user-delegated architectural decision, 2026-10-25).  
**Scope:** Design only; no implementation or test results claimed.  
**Applies to:** DOC-009, DOC-010, DOC-011, DOC-012, DOC-014

## Decision

Extension manifests declare identity, version, compatibility, capabilities, effects, dependency bounds, permissions and lifecycle hooks. Resolution and authorization occur before activation; failing activations roll back. Runtime tool mount does not grant permissions. Host process groups are lifecycle controls, not sandboxes; untrusted execution requires an isolated backend.

## Rationale

Prefer deterministic, inspectable contracts; fail-closed execution where a boundary can cause external effects; keep the universal kernel independent from domain frameworks.

## Rejected alternatives

- Silent permissive fallbacks that conceal missing context, policy, replay data, or provider features.
- Inferring external-effect success or duplicate safety from model reasoning.
- Binding the SDK to one provider, application domain, or deployment substrate.

## Consequences and required validation

Dependency cycles, invalid grants, rollback, isolation and hot-unload tests required.

Implementation compliance remains **unverified**. Future changes require a superseding ADR and cross-document reconciliation.
