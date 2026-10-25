# ADR-012 — Immutable Profiles and Run Configuration Snapshots
**Status:** Accepted as design default · 2026-10-25

## Decision
Published agent profiles are immutable and versioned. Every run stores or references a recoverable effective configuration snapshot, provenance, and digest before provider or effectful tool dispatch. A new active profile version does not alter existing runs.

## Consequences
Repeatability improves; durable resume checks compatibility and suspends safely on missing pinned components. Rollback changes defaults for future runs, not historical runs.
