
# Universal Agent Harness

**Documentation-only design baseline. No implementation code or production verification is included.**

This edition integrates v1.5 configuration/profile/optimization requirements **into the original owning specifications** rather than adding chronological addenda. The five original architecture sections, six kernel responsibility groups, twelve platform services, six infrastructure adapter categories and three packages remain intact.

## Read first
1. `docs/01-foundation/UNIVERSAL_AGENT_HARNESS_PRD.md`
2. `docs/01-foundation/SYSTEM_ARCHITECTURE.md`
3. `docs/02-kernel/PUBLIC_API_AND_CONTRACTS.md`
4. `docs/03-platform/EXTENSION_AND_PLUGIN_SYSTEM.md`
5. `docs/05-delivery/IMPLEMENTATION_ROADMAP.md`
6. `docs/05-delivery/IMPLEMENTATION_PLAN.md`
7. `docs/CONSOLIDATION_VALIDATION.md`

The 3 supporting specification documents remain as detailed companion references. Existing ADRs remain preserved for architectural decisions. Individual normative documents no longer use release history sections; repository changes are summarized in `CHANGELOG.md`.

The visualization library contains 38 active numbered VIS diagrams (VIS-016 is retired) and six original presentation-series diagrams. Each diagram is maintained exclusively as a self-contained `*.source.md` file with embedded Mermaid code. Other visualization formats and rendered assets are intentionally excluded.


## Architecture visualization quick review

The six original presentation-series diagrams in `visualizations/01_*` through `visualizations/06_*` are retained as `*.source.md` files with Mermaid code. For numbered diagrams, open `visualizations/diagrams/VIS-XXX-*/VIS-XXX.source.md`. Render diagrams on demand from their Markdown Mermaid blocks.

## Product scope — embeddable library

The harness is a reusable model-agnostic runtime library. RAG, coding, research, DevOps and workflow agents are **developer-built applications**, not built-in agent products. Developers pass direct `HarnessConfig` to the runtime and may supply optional capability implementations. The SDK does not own agent profiles, publication, inheritance, registry, promotion or rollback. Each run still pins an immutable resolved configuration for auditability, recovery and evaluation. See `docs/FINAL_LIBRARY_ARCHITECTURE_BASELINE.md`.


## Engineering kickoff

Project teams should begin with [docs/05-delivery/START_HERE.md](docs/05-delivery/START_HERE.md), then use the phase playbooks and tracking CSVs before implementation.
