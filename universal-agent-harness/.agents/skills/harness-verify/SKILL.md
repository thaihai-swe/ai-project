---
id: skill-harness-verify
name: harness-verify
description: "Review a completed feature and record a manual closeout decision."
tags: ['review', 'closeout']
triggers: ['review feature', 'close feature', 'harness verify']
---
# Harness Verify

## At a Glance

| | |
|---|---|
| **Reads** | `spec.md`, `plan.md`, `tasks.md`, changed source, `session-extracts.md` |
| **Writes** | `review.md`, then `status.md` through `skill-exit` |
| **Key CLI** | `skill-enter --skill harness-verify --feature <slug>`, `skill-exit --skill harness-verify --feature <slug>` |
| **Handoff** | `/context-memory` after a passing decision; `/spec-implement` when changes are required |

## Procedure

1. Enter the skill and read the feature artifacts and changed source.
2. Review each acceptance criterion against the changed behavior. Record the source and observation that support each conclusion.
3. Review the design and security impact. Record findings in `review.md` with `references/review-template.md`.
4. Record one decision: `Pass`, `Pass with Follow-Up Debt`, or `Fail`. A failed review returns to `/spec-implement` with `--phase ChangesRequested`.
5. For a passing review, write `## Post-Ship Sync` in `session-extracts.md`. Use `no candidates` when there are no memory candidates.
6. Run `skill-exit --skill harness-verify --feature <slug> --handoff context-memory`. The CLI checks the decision and sync record before Done. It does not assess their quality.

## Rules

- Only this skill may move a feature to Done.
- Keep Standards and Spec findings separate.
- Report unknown or missing evidence. Do not infer a pass from a missing record.
- Use manual judgment for the decision. No automated quality gate runs at closeout.
