# Rendering and editability notes

This package contains **35 original Mermaid sources**, **35 exported SVG diagrams**, **35 exported PNG diagrams**, and **35 editable diagrams.net (`.drawio`) documents**.

**Important distinction:** `VIS-###.svg`, `VIS-###.png`, and `VIS-###.drawio` are automatically constructed **Graphviz interpretations of Mermaid sources**, not direct Mermaid engine renders. They are usable as alternative layouts but can simplify specialized Mermaid syntax (sequence, class, state, and ER diagrams). Treat the `.mmd` source and the owning specification as authoritative. The `.drawio` objects are editable shapes and connectors, not raster backgrounds.

The `.render.dot` file is the exact Graphviz source used for SVG/PNG; the `.dot` file is a prior simplified alternate reference. For Mermaid-exact exports, use Mermaid CLI or mermaid.live with the `.mmd` files.

Review specialized charts and ensure semantic arrows and labels before publication. In particular, this alternate parser is best for simple flowcharts and not an engineering-grade renderer for all Mermaid syntax.
