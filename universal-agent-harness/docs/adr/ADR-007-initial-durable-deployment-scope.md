# ADR-007 — Initial durable deployment scope

**Status:** Accepted for design baseline v1.0.0 (user-delegated architectural decision, 2026-10-25).  
**Scope:** Design only; no implementation or test results claimed.  
**Applies to:** DOC-007, DOC-012, DOC-013, DOC-016

## Decision

Initial supported durable adapter is SQLite WAL on a single trusted host with fenced exclusive writer ownership; one process responsible for recovery. Distributed multi-host leases and replication are out of scope for the initial release. SQLite WAL is not a distributed consensus system. Ephemeral runs do not require a journal.

## Rationale

Prefer deterministic, inspectable contracts; fail-closed execution where a boundary can cause external effects; keep the universal kernel independent from domain frameworks.

## Rejected alternatives

- Silent permissive fallbacks that conceal missing context, policy, replay data, or provider features.
- Inferring external-effect success or duplicate safety from model reasoning.
- Binding the SDK to one provider, application domain, or deployment substrate.

## Consequences and required validation

Topology constraints and crash recovery included in deployment acceptance tests.

Implementation compliance remains **unverified**. Future changes require a superseding ADR and cross-document reconciliation.
