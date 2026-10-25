# Canonical Artifact Contracts

> **Authority:** `core.task_graph`, `skills/_shared/status-template.md`

## 1. Feature artifacts

Feature artifacts live in `artifacts/features/<slug>/`.

| File | Role |
| --- | --- |
| `status.md` | Delivery phase and high-level progress. Do not hand-edit `- Phase:`. |
| `spec.md` | Acceptance criteria with `AC-*` identifiers and problem statement |
| `plan.md` | Approach, public seams, module map, risks, and proof surfaces |
| `tasks.md` | Granular `T-NNN` items with status, evidence, and AC links |
| `review.md` | Two-axis review (Standards vs Spec), decision, and follow-up |
| `analysis.md` | Research findings when `/spec-research` ran |
| `session-extracts.md` | Feature-local candidates; `## Post-Ship Sync` required before `Done` |

ADRs live in `corebase-specharness/project/adr/` as `NNNN-<slug>.md`; `ADR-NNN` remains the logical identifier.

## 2. AC / task linkage and slicing

Every acceptance criterion maps to at least one task (`Covers: AC-001`). Every Done task includes observed evidence. Task IDs use `T-NNN` only; older `TASK-*` IDs are not parsed.

- **Tracer bullet slices:** Prefer vertical slices cutting across all layers a task touches.
- **Expand–Contract refactors:** For wide mechanical changes, sequence as expand (add new) → migrate (batch call sites) → contract (delete old).
- **Public seams:** Review behavior through declared public interfaces.

## 3. Review evidence

- Before marking a task Done, record an observed result that relates to the task.
- Review the changed behavior and acceptance criteria in `review.md`.
- Record visual evidence for UI changes when visual behavior matters.
- Keep Standards and Spec findings separate.
- Set `- Phase:` through `skill-exit` or `status-set`.

`Done` requires `skill-exit --skill harness-verify`, a passing decision in
`review.md`, and a `## Post-Ship Sync` heading in `session-extracts.md`.
The CLI checks that these records exist. The reviewer decides their quality.
