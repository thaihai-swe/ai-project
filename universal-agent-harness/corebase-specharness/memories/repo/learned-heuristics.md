# Learned Heuristics

## Purpose

Append-only ledger of evidence-backed operational heuristics discovered during feature delivery and debugging in this repository. Managed via `/context-memory`.

## Entry Template

<!--
### LH-<NNN>: <Concise Rule Title>
- **Trigger:** <When does this heuristic apply?>
- **Rule:** <Concrete rule or guidance to follow>
- **Evidence:** <Observable failure or feature experience that proved this>
-->

## Heuristics

### LH-001: Task evidence must be observable
- **Trigger:** Defining completion criteria in `tasks.md` or reviewing a feature.
- **Rule:** Every task must name an observable result and record what was seen.
- **Evidence:** Unsupported completion claims hide missing behavior.

### LH-002: Locate the first incorrect boundary before fixing
- **Trigger:** Investigating a bug or regression report.
- **Rule:** Record the reported symptom and trace it to the first incorrect boundary before editing code.
- **Evidence:** Speculative fixes can mask the cause or change unrelated behavior.
