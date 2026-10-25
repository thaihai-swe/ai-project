# Universal Agent Harness — Editable Diagram Sources

These six diagrams are **reconstructions**, not the native source of the AI-generated PNG images. The original images were rendered by an image-generation model. Consequently Mermaid/DOT outputs represent the same architecture and intended flows but **will not be pixel-identical**.

## Files

Each numbered folder contains:
- `.mmd`: editable Mermaid diagram source (preferred for architecture documentation)
- `.dot`: editable Graphviz DOT source (alternative layout engine)
- `.png`: the reference AI-generated image

| ID | Name |
|---|---|
| 01 | Product architecture |
| 02 | Kernel internal architecture |
| 03 | Kernel lifecycle & state machine |
| 04 | Tool execution & security flow |
| 05 | Run state, event model & durable recovery |
| 06 | Implementation roadmap |

## Editing and exporting

Mermaid: Open the `.mmd` in https://mermaid.live or in VS Code with a Mermaid extension; export SVG/PNG.

Graphviz: `dot -Tsvg 01_product_architecture.dot -o diagram.svg` (run inside the corresponding folder).

For fully controllable corporate visuals, use SVG as the review/export artifact and `.mmd` or `.dot` as the authoritative source.

## Important diagram caveats

The state-machine diagram is a simplified presentation view; normative legal transitions must be taken from DOC-005. The tool-security diagram corrects the image's overly broad automatic JSON-repair suggestion and places durable effectful tool-intent recording **before** dispatch. The roadmap is proposed phases rather than verified delivery progress.
