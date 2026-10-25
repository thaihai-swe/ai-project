# Architecture

> Ownership: `Adopter-owned`
> Status: Draft from repository evidence; `[USER REVIEW NEEDED]`

This repository is a design/documentation archive for a proposed Python SDK, not an implemented application. It also includes CoreBase SpecHarness tooling; keep its workflow details out of the product architecture below. Sources: `README.md`, `docs/00-product/PRODUCT_VISION_AND_SCOPE.md`, and `docs/02-architecture/SYSTEM_ARCHITECTURE.md`.

## System Snapshot

- Repository type: Design and documentation archive; bundled SpecHarness tooling is separately executable.
- Primary runtime(s): Python 3.10+ is documented for bundled SpecHarness tooling. The proposed SDK runtime is Python, but its version is `[UNKNOWN]`.
- Main entrypoints: No proposed SDK entrypoint is implemented. Repository orientation starts at `README.md`; bundled CLI is `corebase-specharness/scripts/core/cli.py`.
- Deployment shape: No SDK deployment exists in this repository. Proposed deployment shape is `[UNKNOWN]`.
- Confidence: High for repository/documentation status; design is explicitly marked implementation pending in `docs/02-architecture/SYSTEM_ARCHITECTURE.md`.

## Top-Level Components

| Component | Responsibility | Key Paths | Notes |
| - | - | - | - |
| Product, requirements, and design documentation | Defines the proposed SDK scope and contracts | `docs/00-product/`, `docs/01-requirements/`, `docs/02-architecture/`, `docs/03-design/`, `docs/adr/` | Documentation only; not proof of implementation |
| Documentation index and visualizations | Navigation and Mermaid architecture diagrams | `docs/DOCUMENTATION_MASTER_INDEX.md`, `visualizations/` | Source documents are Markdown |
| CoreBase SpecHarness | Repository workflow and memory tooling | `corebase-specharness/` | Separate from the proposed Universal Agent Harness product |

## Runtime Boundaries

- Product design boundary: proposed application → kernel contracts → optional platform services/adapters. Concrete services are injected; core must not depend on extensions or evaluation tooling. Source: `docs/02-architecture/SYSTEM_ARCHITECTURE.md`.
- Trust boundary (design): caller-bound identity is trusted; provider completions, retrieved documents, and tool output are untrusted. Tool authorization remains in the kernel path. Adoption confirmation: `[USER REVIEW NEEDED]`.

## Safe Change Guidance

- High-risk areas: tool authorization, provider/tool/retrieval trust handling, tenant-scoped storage, durable side-effect recovery, and sandbox claims (design risks; no SDK implementation present).
- Required proof: `[USER REVIEW NEEDED]`; distinguish documented contracts from behavior verified in code.

## Architectural Decision Records (ADRs)

Record lasting decisions via `/spec-adr`. Full write contract and ledger:
`corebase-specharness/memories/repo/adr-log.md`. Artifacts live in
`corebase-specharness/project/adr/NNNN-<slug>.md`.
