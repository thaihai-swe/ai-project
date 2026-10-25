# Universal Agent Harness — Visualization Source Library

**Version:** v1.2.0  
**Scope:** All 35 controlled architecture visualizations in the Universal Agent Harness documentation library.

## Purpose
This bundle standardizes every visualization as an editable source asset so the team can update diagrams without redrawing images manually.

## Authoritative formats
1. **Mermaid (`.mmd`)** — source of truth for all 35 visualizations.
2. **Graphviz DOT (`.dot`)** — simplified alternate source for teams that prefer Graphviz.
3. **Markdown (`.md`)** — metadata, purpose, and review notes for each visualization.
4. **PNG** — convenience reference images only, not authoritative diagram source.

## Folder convention
Each visualization lives in its own folder:

```text
Universal_Agent_Harness_Visualization_Source_Library_v1.2.0/
  docs/visualizations/
    VISUALIZATION_MASTER_PLAN.md
    REGISTRY.csv
    REGISTRY.md
    STYLE_GUIDE.md
    MERMAID_RENDERING_GUIDE.md
    diagrams/
      VIS-001-system-context/
        README.md
        VIS-001.mmd
        VIS-001.dot
        VIS-001.source.md
```

## Design rule
- **Editable Mermaid is the source of truth.**
- DOT files are maintained as alternate editable views.
- Reference PNGs may exist, but they must never override the normative source diagram.

## Included reference PNGs
The following six reference PNGs from previous work are included under `docs/visualizations/reference-pngs/`:
- Product architecture
- Kernel internal architecture
- Kernel lifecycle & state machine
- Tool execution & security flow
- Run state, event model & durable recovery
- Implementation roadmap

## Recommended future workflow
- Edit `.mmd` first.
- Regenerate rendered SVG/PNG for docs and presentations.
- Update the per-diagram `README.md` revision note.
- Review the diagram against its normative owner document before sign-off.

## v1.3.0 exports
Each of 35 diagram folders now also includes `.drawio`, `.svg`, `.png`, and `.render.dot`. See `docs/visualizations/RENDERING_AND_EDITABILITY_NOTES.md` for fidelity limits.
