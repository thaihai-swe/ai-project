# Product Sense

> Ownership: `Adopter-owned`

Fill during `/starter-init`. Used by `/spec-requirements` and `/spec-research`.

## Product Vision

- Proposed: a model-agnostic, composable Python execution foundation that helps AI application developers reuse run lifecycle, provider, tool, policy, and recovery primitives. Source: `docs/00-product/PRODUCT_VISION_AND_SCOPE.md`.
- Status: draft for review; this repository does not contain the proposed SDK implementation.

## Problem Statement

- The design documents identify duplicated agent execution plumbing, inconsistent safety, provider coupling, and difficult operational debugging as the problem. This is a documented product hypothesis, not independently validated user research.

## Target Users & Personas

| Persona | Role | Primary Goal | Key Pain Point |
|-|-|-|-|
| AI application engineer | Builds RAG, coding, research, or workflow applications | Reuse execution primitives while retaining application-owned behavior | Repeatedly building runtime plumbing |
| Platform/security engineer | Reviews shared runtime boundaries and operations | Make authorization, isolation, and audit behavior explicit | Inconsistent safety and hard-to-debug operations |
| Evaluator/library maintainer | Builds evaluations, adapters, or extensions | Compare behavior and integrate components through stable contracts | Provider or framework coupling |

## Success Metrics

| Metric | Current | Target | Measurement Method |
|-|-|-|-|
| Latency, availability, cost, and recovery objectives | `[UNKNOWN]` | `[UNKNOWN]` | `[USER REVIEW NEEDED]`; PRD calls for declared benchmark workload/provider but adopter targets are not set |

## Domain Context & Business Rules

- Proposed runtime is domain-neutral; RAG, coding, SRE, and workflow applications remain downstream compositions. The runtime does not replace application identity management or business controls. Source: product vision.

## Competitive / Market Context

- Alternatives and differentiators.

## Product Principles

1. Keep the kernel small and independent from optional extensions and evaluation tooling.
2. Treat provider, retrieved, and tool content as untrusted; authorization belongs in the execution path.
3. Measure behavior and state contracts without claiming unverified implementation.

## User Journeys

`[USER REVIEW NEEDED]` — user journeys have not been validated with adopters.

## Open Questions

- Confirm the product identity and proposed scope.
- Set numerical latency, availability, cost, and recovery targets, or confirm that none are established yet.
- Confirm the adopted trust boundary and security scope.
- Confirm target user priorities and success measures.
