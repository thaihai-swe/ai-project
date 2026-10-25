# Universal Agent Harness — Architecture Visual Design System v1.4.0

## Design language
A documentation-first visual system based on the original light, rounded-card architecture reference: warm-neutral/near-white canvas; softened borders; legible typography; consistent spacing and clear reading order.

## Palette
| Meaning | Fill | Border |
|---|---|---|
| Canvas | `#F8FAFC` | — |
| Standard cards | `#FFFFFF` | `#CFD8E3` |
| Kernel and model runtime | `#E8F2FF` | `#79A8EB` |
| Extensions / plugin capabilities | `#F2ECFF` | `#A996D8` |
| Security / approval | `#FFF2D9` | `#E4B15C` |
| Persistence / data / events | `#EEF5F8` | `#90B9CB` |
| Evaluation / observability | `#E8F7EE` | `#7DB69A` |
| Failure / denial / uncertainty | `#FDE8E8` | `#E49A9A` |
| Primary text | `#18283A` | — |
| Connectors | `#91A2B6` | — |

## Format governance
- **Mermaid is authoritative.** The original 35 `.mmd` sources have not been changed in this visual refresh.
- `.render.dot` is an alternate **Graphviz layout conversion** using the v1.4 theme.
- `.drawio` may be opened and edited in diagrams.net; its shapes and connectors have been styled when the XML could be parsed safely.
- `.svg` and `.png` are renders of `.render.dot`, **not native Mermaid renders**.
- All 35 diagrams require subject-matter design verification against their owning specifications before using exported diagrams for formal architecture approval. Styling cannot repair an underlying semantic mismatch.

## Authoring guidance
1. Begin with the owner DOC and Mermaid source.
2. Modify Mermaid structure and labels; review safety-critical edges manually.
3. Synchronize Graphviz and Draw.io where desired; these are alternate presentations, not round-trip translations.
4. Regenerate SVG and PNG, retain naming by VIS ID, and update revision notes.
5. Review readability at normal documentation zoom and note any simplified arrows or omitted detail.
