# Visualization Style Guide

## Objective
Create consistent, reviewable architecture visuals across the full product.

## Standard choices
- Light background, clean spacing, minimal clutter.
- Consistent naming with `VIS-###` identifiers.
- Titles should match the registry title.
- Prefer top-to-bottom flow for lifecycle/process diagrams.
- Prefer left-to-right flow for context and integration maps when readability benefits.
- Keep node labels concise; move detailed notes into captions or `README.md`.
- Use Mermaid as the authoritative technical source.

## Color intent (for rendered outputs)
- Kernel / core concepts: blue.
- Extensions / platform services: purple.
- Eval / quality concepts: green or pink depending on context.
- Warnings / risk / approval: amber.
- Failures / denied / terminal error: red.

## File naming
- `VIS-001.mmd` — authoritative Mermaid source
- `VIS-001.dot` — alternate Graphviz source
- `VIS-001.source.md` — original design note / source excerpt
- `README.md` — per-visualization metadata
