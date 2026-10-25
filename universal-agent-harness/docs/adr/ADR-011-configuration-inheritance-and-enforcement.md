# ADR-011 — Layered Configuration and Non-Bypassable Policy
**Status:** Accepted as design default · 2026-10-25

## Decision
Configuration merges platform → organization → profile → run override, but effective grants are capped by higher-level authorization. Optional capabilities use `inherit`, `enabled`, or `disabled`. Unknown capabilities, invalid schemas and unresolved dependencies fail closed.

## Reason
Supports flexible application customization without compromising tenant isolation, mandatory authorization, or sandbox constraints.

## Consequences
Core receives immutable validated `EffectiveConfig`. Extension services implement layered resolution and policy-approved activation. Runtime overrides require an explicit allowlist.
