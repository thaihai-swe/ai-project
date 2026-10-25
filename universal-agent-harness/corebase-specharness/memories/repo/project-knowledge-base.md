# Project Knowledge Base

Durable descriptive knowledge for this repository. Managed via `/starter-init` and `/context-memory`.

## Preserved Behavior Baseline

- This is a design/documentation repository, not a runnable Universal Agent Harness SDK; do not describe proposed contracts as implemented behavior. Evidence: `README.md` and `docs/02-architecture/SYSTEM_ARCHITECTURE.md`.
- The existing PRD is the sole requirements document; README states there is no separate feature-specification catalog or requirements-traceability register. Preserve that document structure unless an approved decision changes it.
- The design requires provider-produced tool calls to be treated as intent, with authorization enforced in the kernel execution path; untrusted content cannot grant authority. Evidence: `README.md` and `docs/02-architecture/SYSTEM_ARCHITECTURE.md`.

## Operational Watchouts & Gotchas

- Distinguish the proposed `agent-harness-*` packages from the bundled CoreBase SpecHarness CLI; the latter is not the product SDK.
- Product vision and architecture documents include proposed designs and open decisions. Confirm each contract's status before treating it as approved or implemented.
- No SDK package manifest, executable product source, test suite, or deployment configuration was found during starter-init archaeology.

## System Pointers

- Architecture & Components: See `corebase-specharness/project/architecture.md`.
- Tech Stack & Dependencies: See `corebase-specharness/project/tech-stack.md`.
- Project Constraints & Compliance: See `corebase-specharness/project/project-constraints.md`.
- Domain Vocabulary: See `corebase-specharness/project/glossary.md` and `corebase-specharness/memories/domain/`.
- Normative Policies: See `corebase-specharness/memories/repo/core-policies.md`.
- Architecture Decisions: See `corebase-specharness/memories/repo/adr-log.md`.
