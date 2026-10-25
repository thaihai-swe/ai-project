---
id: skill-spec-implement
name: spec-implement
description: "Execute implementation work task-by-task. Uses the approved spec, plan, and task list to drive code changes with strict status tracking and validation."
tags: ['spec', 'implementation', 'delivery']
triggers: ['implement', 'code', 'build', 'deliver']
---
# Spec Implement

## At a Glance

| | |
|---|---|
| **Reads** | `security.md`, `code-design.md`, `spec.md`, `plan.md`, `tasks.md` |
| **Writes** | Project source, `tasks.md`, `status.md` (`Implementing`), `session-extracts.md` `[CANDIDATE]` |
| **Key CLI** | `python3 corebase-specharness/scripts/core/cli.py skill-enter --skill spec-implement --feature <slug>`, `python3 corebase-specharness/scripts/core/cli.py task-start --feature <slug> --task <T-NNN>`, `python3 corebase-specharness/scripts/core/cli.py context-load --skill spec-implement --feature <slug> --task <T-NNN>`, `python3 corebase-specharness/scripts/core/cli.py skill-exit --skill spec-implement --feature <slug> --handoff harness-verify` |
| **Handoff** | `/harness-verify` |
| **Session** | `.corebase-specharness/sessions/<slug>/session.md` (`## Objective`, `## Progress`, `## Handoff`) |

## Overview

Execute `tasks.md` one locked task at a time. Record observed evidence for each task. Use an approved `tasks.md` or resume an in-progress task.

## Execution Modes & Profiles

| Mode | Task State | Actions |
|---|---|---|
| `task-execution` | `Not Started` | `task-start` → inspect → implement → review → `task-done` |
| `mid-task-resumption` | `In Progress` | Inspect current work and continue the task |
| `task-blocked` | `Blocked` | `task-block`, note, escalate or `/spec-plan` |

## Step-by-Step Execution Workflow

1. **Pre-flight**:
   - `python3 corebase-specharness/scripts/core/cli.py skill-enter --skill spec-implement --feature <slug> --intent "<request>"`.
   - Pass `--full` only when reloading. See `skills/_shared/context-protocol.md`.
   - If `spec.md` is newer than `plan.md` approval, stamp `[:HALT STALE — spec amended after plan approved]` and route to `/spec-plan`.

2. **Task Selection & Locking**:
   - `python3 corebase-specharness/scripts/core/cli.py task-check --feature <slug>` → next ready `T-NNN`.
   - `python3 corebase-specharness/scripts/core/cli.py task-start --feature <slug> --task <T-NNN>`. Never edit checkboxes by hand.
   - `python3 corebase-specharness/scripts/core/cli.py context-load --skill spec-implement --feature <slug> --task <T-NNN> --intent "<request>"`. Omit `--full` in the same uncompacted chat. Compiler injects only the active task + direct deps.
   - If no ready `T-NNN`, halt. Do not code against the full list.

3. **Inspect & implement**:
   - Read the current behavior and the task's planned public seam.
   - For a defect, record the observed symptom before changing code.
   - Missing seam → `[:HALT STALE — spec amended after plan approved]` or `/spec-plan`.
   - Stay inside the task boundary. Follow `code-design.md`. Embed `AC-*`/`T-NNN`.

4. **Review & Simplification**:
   - Review the diff against the task and acceptance criteria.
   - **Code Simplification**: Delegate a focused pass (or invoke a code-simplifier subagent) to inspect the diff for unrequested abstractions: remove single-implementation interfaces, redundant helpers, speculative wrappers, or dead imports. Keep only what the locked task demanded.
   - Record the observed result and any remaining uncertainty.

5. **Close**:
   - `python3 corebase-specharness/scripts/core/cli.py task-done --feature <slug> --task <T-NNN> --evidence "<observed result>"`.
   - Blocked: `python3 corebase-specharness/scripts/core/cli.py task-block --feature <slug> --task <T-NNN> --note "<reason>"`.
   - Append `[CANDIDATE]` lessons to `session-extracts.md`.
   - More tasks → Step 2 + `context-load --task`. Do not re-run `skill-enter`. All done → `python3 corebase-specharness/scripts/core/cli.py skill-exit --skill spec-implement --feature <slug> --handoff harness-verify`.

## Anti-Patterns & Red Flags

- Coding without `task-start` on a `T-NNN`.
- Refactoring unrelated files.
- `task-done` with empty or unsupported `--evidence`.

## Core Rules

- Every edit MUST be scoped to a locked `T-NNN`.
- After `task-start`, coding turns MUST use `context-load --task T-NNN`.
- `task-done` REQUIRES non-empty `--evidence`.
- Native features before new dependencies.
- Pass `--full` only after compact, new chat, reload request, or stale pack.
