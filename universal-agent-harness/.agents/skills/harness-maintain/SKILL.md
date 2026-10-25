---
id: skill-harness-maintain
name: harness-maintain
description: "Inspect kit configuration and propose bounded maintenance actions."
tags: ['harness', 'maintenance', 'diagnostics']
triggers: ['maintain harness', 'harness health', 'diagnose harness', 'improve harness']
---
# Harness Maintain

## At a Glance

| | |
|---|---|
| **Reads** | `harness-config.yaml`, `core-policies.md`, feature status files |
| **Writes** | Optional `[DRAFT]` heuristics and user-approved configuration edits |
| **Key CLI** | `status --json`, `memory-audit --json`, `provider-check --json` |
| **Handoff** | Return to caller after the review |

## Procedure

1. Inspect the installed version receipt, manifest ownership, project configuration, and feature status files.
2. Use `memory-audit` and `provider-check` when their operational status matters. Record missing files, stale references, and conflicting instructions.
3. Use `references/diagnosis-map.md` to trace an observed problem to one small change.
4. Draft `[DRAFT]` heuristics for repeated, recorded problems. Present policy and configuration edits for user review before promotion.
5. Report what was inspected, what changed, and what remains unknown.

## Rules

- Keep adopter-owned files and existing repository instructions.
- Record observed evidence for every proposed change.
- Do not promote a draft rule without user review.
