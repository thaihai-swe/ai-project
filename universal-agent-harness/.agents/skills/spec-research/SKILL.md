---
id: skill-spec-research
name: spec-research
description: "Investigate a problem, feature area, bug, or brownfield subsystem and produce one bounded analysis artifact grounded in repository evidence. Use when root cause is unknown or current behavior must be mapped first."
tags: ['spec', 'research', 'exploration', 'root-cause', 'kaizen']
triggers: ['research', 'explore', 'brownfield', 'unknown', 'incident', '5 whys']
---
# Spec Research

## At a Glance

| | |
|---|---|
| **Reads** | `architecture.md`, codebase, domain packs, `status.md` |
| **Writes** | Required: `analysis.md` (`## Findings`, `## High Risk Paths`, `## Open Questions`, `## Kaizen Countermeasures`). Optional: `status.md` (`Researching` → `ResearchComplete`) |
| **Key CLI** | `python3 corebase-specharness/scripts/core/cli.py skill-enter --skill spec-research --feature <slug> --intent "<request>"`, `python3 corebase-specharness/scripts/core/cli.py skill-exit --skill spec-research --feature <slug> --handoff spec-requirements` |
| **Handoff** | `/spec-requirements` (or `/spec-adr` for contested architecture) |
| **Session** | `.corebase-specharness/sessions/<slug>/session.md` |

## Overview

Produce `analysis.md` from repository evidence. Use for bugs, failure tracing, and brownfield mapping before spec or plan when current behavior or root cause is unknown.

## Execution Modes & Profiles

| Mode | Trigger | Output |
|---|---|---|
| `bug-diagnosis` | Bug or regression | Observed symptom and root cause in `analysis.md` |
| `brownfield-map` | Unknown legacy / broad area | Files, deps, risks, preserved contracts |
| `ambiguity-resolution` | Contested design | ADI cycle + throwaway prototype |

## Step-by-Step Execution Workflow

1. **Pre-flight**:
   - `python3 corebase-specharness/scripts/core/cli.py skill-enter --skill spec-research --feature <slug> --intent "<request>"`.
   - Pass `--full` only when reloading. See `skills/_shared/context-protocol.md`.
   - Do not hand-edit `- Phase:`.

2. **Context**:
   - Pass request as `--intent`. Domain packs match `triggers:` in `corebase-specharness/memories/domain/<name>/glossary.md`; note any loaded pack in `status.md`.

3. **Execute (pick mode)**:
   - Delegate broad file exploration or brownfield mapping to a **read-only researcher subagent** when available. Keep its findings summarized; do not merge raw traces into the parent session.
   - *Bug Diagnosis*:
     - Record the observed symptom and the path that produces it. If the path is unknown, mark `[:HALT INCONCLUSIVE]`.
     - Minimise until every remaining element is load-bearing.
     - Record the smallest observed reproduction in `analysis.md` (`## Root Cause Record`).
     - 3–5 ranked falsifiable hypotheses: `"If <X> is the cause, changing <Y> makes the bug disappear / changing <Z> makes it worse."` Show before instrumenting.
     - Inspect one variable at a time. Record the root cause with `references/debugging-checklist.md`.
     - Remove `[DEBUG-<id>]` or note it. Delete or mark throwaway harness. Do not write the production fix here.
   - *Ambiguity*: ADI cycle via `references/analysis-template.md` (`## Architecture / Design Investigation (ADI) Template`).
   - *Brownfield*: deps, contracts, reuse, migration. Use `references/analysis-template.md` (`## Zoom-Out Prompt`).

4. **Author**:
   - Write `analysis.md` via `references/analysis-template.md`. MUST include `## Findings`, `## High Risk Paths`, `## Open Questions`, `## Kaizen Countermeasures`, plus `## Metadata` and `## Recommendation & Next Step`.

5. **Handoff**:
   - Sparse evidence → `[:HALT INCONCLUSIVE]`.
   - Else `python3 corebase-specharness/scripts/core/cli.py skill-exit --skill spec-research --feature <slug> --handoff spec-requirements`.
   - Use `--handoff spec-adr` when a contested architectural choice blocks requirements.

## Anti-Patterns & Red Flags

- Claiming root cause without an observed symptom.
- Writing production code or plans in research.
- Exiting bug-diagnosis without a recorded reproduction.
- Notes that ignore the `analysis.md` schema.

## Core Rules

- Separate facts from inferences; prove hypotheses with code.
- Research produces analysis only. Code belongs to `/spec-implement`.
- No custom unmapped artifacts.
