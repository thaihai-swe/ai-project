---
id: skill-starter-init
name: starter-init
description: "Bootstrap a repository with CoreBase SpecHarness memory and project context."
tags: ['setup', 'init', 'onboarding']
triggers: ['init', 'start', 'setup', 'install']
---
# Starter Init

## At a Glance

| | |
|---|---|
| **Reads** | Target repo structure, stack markers (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`), `harness-config.yaml` |
| **Writes** | Optional: `corebase-specharness/project`, `corebase-specharness/memories/repo` (adopter seeds: `core-policies.md`, `project-knowledge-base.md`, `learned-heuristics.md`, `architecture.md`, `tech-stack.md`, `harness-config.yaml`) |
| **Key CLI** | `python3 corebase-specharness/scripts/core/cli.py init --json`, `python3 corebase-specharness/scripts/core/cli.py memory-audit --json` |
| **Handoff** | `/spec-research` (brownfield) or `/spec-requirements` (greenfield) |
| **Session** | N/A for bootstrap |

## Overview

Bootstrap `corebase-specharness/` directories and customize memory seeds. Detect the repository type and inspect existing code before planning new work.

## Execution Modes & Profiles

| Mode | Condition | Outputs |
|---|---|---|
| `fresh-init` | Empty / uninitialized workspace | Scaffold, inspect, and customize memory |
| `resync-drift` | `harness-config.yaml` exists | Read-only diff pass vs `tech-stack.md` |

## Step-by-Step Execution Workflow

1. **Pre-flight & Scaffold**:
   - `python3 corebase-specharness/scripts/core/cli.py init --json`.
   - Inspect existing `AGENTS.md` and native instruction files; preserve valid rules and surface conflicts.
   - Read `onboarding_readiness` from `init --json` (stacks, preserved files, `[UNKNOWN]` facts).

2. **Archaeology Sweep (Phase A)**:
   - Detect stack markers (`package.json`→node, `pyproject.toml`→python, `go.mod`→go, `Cargo.toml`→rust). Record in `tech-stack.md`.
   - *Greenfield*: empty repo → skip archaeology.
   - *Brownfield*: follow `references/brownfield-mode.md` for read-only inspection. Record in `tech-stack.md`, `architecture.md`, `core-policies.md` (`## Security Policy`), and `project-knowledge-base.md` (`## Preserved Behavior Baseline`).

3. **Memory Customization (Phase B)**:
   - Discover stack and entrypoints; ask the adopter for identity, SLOs, and trust boundaries.
   - Ask unblocked questions in one numbered batch with recommended defaults.
   - Pre-fill seeded files using `references/template-prefill.md`. Mark gaps `[UNKNOWN]` or `[USER REVIEW NEEDED]`.
   - Confirm/edit:
     - `core-policies.md`: normative rules and `## Security Policy`.
     - `project-knowledge-base.md`: `## Preserved Behavior Baseline` and watchouts.
     - `learned-heuristics.md`: keep project-relevant entries.
     - `harness-config.yaml`: set `project_setup.status: ready` and `reviewed_at` after review.
     - `glossary.md`: capture domain terms immediately.

4. **Handoff**:
   - `python3 corebase-specharness/scripts/core/cli.py memory-audit --json`.
   - Report confirmed facts, unknowns, conflicts, and the next skill.
   - External onboarding docs: see `EXTERNAL_SKILLS.md`.
   - Handoff to `/spec-research` (brownfield) or `/spec-requirements` (greenfield).

## Anti-Patterns & Red Flags

- Leaving kit placeholders as project memory.
- Overwriting adopter policies on re-run.
- Modifying source code during Phase A.

## Core Rules

- Phase B customization MUST be completed or explicitly marked `[DEFERRED]`.
- Mark missing facts `[UNKNOWN]`; never guess.
- Look up facts; ask only decisions.
- Preserve headings and stable IDs (`LH-*`).
- Summarize subagent listings before merging into context.
- `AGENTS.md` is the canonical shipped router.
