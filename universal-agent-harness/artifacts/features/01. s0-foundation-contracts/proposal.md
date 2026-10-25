# Feature Proposal

## Metadata
- Feature slug: `s0-foundation-contracts`
- Profile: `Complex`
- Date / owner: 2026-10-25 / `[UNKNOWN]`

## Problem & Outcome
- Problem statement: The S0 plan groups foundational runtime contracts and offline quality infrastructure, but leaves the C-01/T-01 dependency direction and the core-only security/configuration boundary insufficiently explicit for testable requirements.
- Desired observable outcome: A core-only runtime can be constructed from developer-owned configuration under the S0 stage constraints, with identity, effective configuration, capability contracts, and an offline proof gate specified consistently.
- Non-goals: Implementing SDK code; S1 model execution or event streaming; S2 tool dispatch/policy service; S3 durable recovery; S4 full optional capability registry/activation; managed agent profiles; real provider/network integrations.

## Proposed Approach
- High-level architecture / public seams: Define X-01/T-02 and the T-01 contract before C-01 implementation; C-01 produces the validated immutable T-01 value. Bind run/session identity to trusted host context. Core provides a restrictive deny-all policy by default so runtime construction needs no extension. Keep capability registration/activation and full optional resolution out of S0. Bound Q-01 to packaging/import-boundary checks, deterministic mocks/IDs/clocks, and core-only configuration contract checks.
- Alternatives rejected and why (Design-it-Twice comparison):
  - **A — Contract-first (selected):** Specify T-01’s contract before C-01 implementation; C-01 then produces it. This removes the listed dependency cycle while preserving T-01 as a named cross-layer contract. **B — Resolver-first** (treat T-01 solely as C-01 output and remove it as a prerequisite) was not selected.
  - **Core-only mandatory policy (selected):** Core provides a restrictive deny-all policy by default. This preserves DOC-006’s mandatory policy contract without making extension installation necessary. The alternative was requiring the host to inject a policy implementation.
  - **Q-01 proof scope (selected):** Packaging/import-boundary checks, deterministic mocks/IDs/clocks, and core-only configuration contract checks. The narrower packaging/import-only gate was not selected because it would defer repeatable contract proof.
- Preserved behavior: The repository remains a design archive; plan IDs and package boundaries remain stable; no profile registry is added; core does not import extensions/evals; no S0 network/provider-key requirement; security grants cannot be expanded by untrusted inputs.

## Risks & Dependencies
- Component dependencies: X-02 supports Q-01; X-01 defines canonical seams; K-04 depends on X-01; T-02 is contract-only in S0; C-01 validates direct config and produces T-01; full capability registry is deferred.
- Security or migration risks: Principal/tenant spoofing, configuration mutation or secret exposure, implicit capability activation, or a permissive default policy would violate documented security boundaries. No implementation or migration is present in this scope.
- Open questions (blocking only): None after adopter selected the recommended options for T-01/C-01 sequencing, core-only mandatory policy fulfillment, and the Q-01 offline gate.

## Disposition
- Approval decision: `Approved` — the adopter selected all three recommended options; acceptance criteria are recorded in `spec.md`.
- Next skill/action: `/spec-plan`
