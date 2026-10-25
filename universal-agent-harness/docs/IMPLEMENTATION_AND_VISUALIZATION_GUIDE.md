# Implementation and Visualization Guide — Planning v1.1.0
**Purpose:** A single navigation page for the end-to-end implementation roadmap and system-design visualization library. **This delivery contains design and planning artifacts only, no product code.**

## Start here
1. DOC-018 `05-delivery/IMPLEMENTATION_ROADMAP.md` — 12 phases, release milestones, dependency gates.
2. DOC-019 `05-delivery/IMPLEMENTATION_PLAN.md` — detailed work-item backlog, packages and test layers.
3. `05-delivery/DELIVERY_GATES_AND_ACCEPTANCE.md` — gate dossier rules and stop-ship conditions.
4. `05-delivery/REQUIREMENT_TO_WORK_TRACEABILITY.md` — design/ADR to ticket and test mapping.
5. `visualizations/VISUALIZATION_MASTER_PLAN.md` — authoritative registry of VIS-001–035.
6. `visualizations/rendered/` — four easy-to-review PNG overview images; corresponding editable `.dot` graph sources provided.

## What implementation means
DOC-005–008 establish normative kernel lifecycle/API/journal/context behavior; DOC-009–014 establish services/adapters; DOC-015–017 establish testing/operations/application acceptance. Implementation must be demonstrated through working code and acceptance evidence. This archive is **not** an implementation.

## Role of visualizations
Diagram sources are architecture review aids, not separate sources of authoritative behavior. If a diagram disagrees with its normative document, correct the diagram or explicitly amend the design through change control. Prefer Mermaid `.md` sources for detailed sequence/state/data flows and Graphviz `.dot` sources for high-resolution editorial overviews.

## Out of scope
No generated `packages/`, `examples/`, runnable Python modules or claimed passing engineering tests. No invented completion dates, teams or budget.
