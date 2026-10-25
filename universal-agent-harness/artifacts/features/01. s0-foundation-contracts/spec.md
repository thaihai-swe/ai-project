# Feature Specification

## Metadata
- Feature: `s0-foundation-contracts`
- Profile: `Complex`
- Status: `Approved`
- Owner: `[UNKNOWN]`

## Problem Statement
- Who is affected, what fails, and why now: Implementers of the proposed Universal Agent Harness do not yet have a coherent, testable S0 contract for core-only construction, identity, configuration, capability descriptors, package boundaries, and offline proof. The S0 plan assigns these areas but has an ambiguous C-01/T-01 dependency and leaves its first quality gate broad. No SDK implementation exists yet, so this is the point to settle requirements before implementation planning.

## Outcome
- Observable result: A developer can construct a core-only runtime from direct developer-owned configuration without extensions, live provider credentials, network side effects, or managed profiles; its identity/configuration/capability contracts and minimum offline proof are explicit and verifiable.
- Minimum useful release: S0 contracts and core-only construction boundary are specified, with the S0 package/import and deterministic offline gate. Model execution and optional integrations remain future stages.

## Scope
- In scope:
  - X-01 — public SDK API and canonical types.
  - K-04 — host-trusted run/session identity.
  - C-01 / T-01 — direct configuration validation and immutable effective-configuration contract, with T-01 defined before C-01 produces resolved values.
  - T-02 — shared capability/provider/tool descriptor contracts only; no registry service.
  - X-02 / Q-01 — package and import boundary plus deterministic offline mocks/IDs/clocks and core-only configuration contract checks.
  - A restrictive deny-all policy is the core-only default; no unconfigured policy path may grant tool authority.
- Out of scope / non-goals:
  - Implementing this specification in the current research/requirements phase.
  - Working model loop, provider streaming, event delivery, context assembly, steering/cancellation execution, or runnable application example (S1).
  - Tool catalog, dispatch, policy service integration, scheduler, sandbox, or live external APIs (S2+).
  - Persistence, durable recovery, approvals, or replay (S3+).
  - Optional capability registry, activation lifecycle, or full extension resolution (S4+).
  - Managed agent profiles, profile registry, profile publication, or required provider credentials.
- Preserved behavior:
  - This repository remains design documentation; the specification does not claim behavior is implemented.
  - Preserve the architecture’s three package boundaries and inward dependency direction: core does not import extensions or evals.
  - Preserve host ownership of principal/tenant identity, direct developer-owned `HarnessConfig`, immutable run-bound effective configuration, and the distinction between declared capability and authorization.
  - Preserve S0’s network-free acceptance and the plan’s existing component IDs; full optional services stay deferred.

## User Stories & Journeys (Moderate/Complex)

Prioritize independently observable journeys. P1 is MVP.

### User Story 1 - Construct the core-only foundation (Priority: P1) MVP
- Description: As an application developer, I can define direct runtime configuration and construct the core without installing extensions or configuring a live provider.
- Why this priority: Runtime construction and its trusted configuration boundary are the foundation for every later stage.
- Observable result: Valid direct configuration yields a runtime and immutable effective-configuration contract without network activity; absent explicit host policy, the policy state is restrictive deny-all.
- Linked ACs: `AC-001`, `AC-002`, `AC-003`, `AC-004`

### User Story 2 - Prove the foundation offline (Priority: P1) MVP
- Description: As a maintainer, I can verify package boundaries and S0 contracts reproducibly without network access or paid provider credentials.
- Why this priority: A deterministic offline gate is required before later runtime behavior can be trusted or compared.
- Observable result: The core-only import and contract checks pass offline using deterministic IDs, clocks, and mocks.
- Linked ACs: `AC-005`, `AC-006`, `AC-007`

## Acceptance Criteria

- `AC-001`: Given valid direct developer-owned configuration and only the core package, when the runtime is constructed, construction succeeds without installing an extension, selecting a managed profile, supplying a live provider credential, or opening a network connection. If no explicit host policy is supplied, the resulting policy contract is restrictive deny-all. **Verification:** core-only construction and default-policy contract checks in the S0 offline suite; network disabled and provider credentials absent.
- `AC-002`: Given the public runtime contract, it exposes construction from `HarnessConfig` and keeps `start`, read queries (`get_run`), subscription (`subscribe`), control commands (`steer`, `cancel`), and `resume` as distinct typed operations; `start(RunInput)` returns a `RunReceipt`, not the canonical `run -> AsyncIterator` form. Ephemeral resume is represented as unsupported. **Verification:** public API/type contract checks against DOC-006’s canonical surface.
- `AC-003`: Given a host-supplied principal and tenant context, when run/session identity is assigned, principal and tenant values are sourced only from that trusted host context, and run/session identifiers are opaque. User-supplied content or untrusted metadata cannot replace identity fields. **Verification:** identity contract tests with forged user-content and metadata values; trusted identity remains unchanged.
- `AC-004`: Given direct `HarnessConfig`, the T-01 contract is defined before the C-01 resolver; C-01 produces a validated immutable `EffectiveConfig` associated with the run. Invalid configuration is rejected before external effects, canonical-equivalent configurations have the same digest, and serialized configuration/provenance contains only redacted secret references. No profile identity is required. **Verification:** deterministic configuration contract checks for validation, immutability, digest equality, redaction, and run association.
- `AC-005`: Given a T-02 capability descriptor or provider requirement, its shared contract can express stable identity/version, declared capabilities and compatibility/dependency metadata without requiring a registry. Descriptor registration/description alone performs no activation and grants no tool authority. **Verification:** descriptor schema and side-effect-free contract checks; no registry or adapter activation is present in the S0 fixture.
- `AC-006`: Given the published package boundaries, importing or installing the core-only package does not import or require extensions or evals, and the offline test harness enforces this dependency boundary. **Verification:** package/import-graph gate in the S0 suite with extensions/evals unavailable.
- `AC-007`: Given the S0 contract suite, it runs without network access or provider credentials and uses controllable deterministic IDs, clocks, and provider/configuration mocks; it proves core-only configuration construction and the contract checks in `AC-001`–`AC-006`. **Verification:** run the X-02/Q-01 S0 offline gate with network disabled and credentials absent; record a passing result and machine-readable test output.

## Non-Functional Requirements

- `NFR-001`: S0 construction and contract verification MUST NOT require external network access or live provider credentials. Linked ACs: `AC-001`, `AC-006`, `AC-007`.
- `NFR-002`: S0 contract checks MUST be repeatable with deterministic IDs, clocks, and mocks. Linked ACs: `AC-007`.
- `NFR-003`: Core package dependency boundaries MUST remain enforceable without importing extensions or evals. Linked ACs: `AC-006`.

## Constraints and Risk
- Constraints: Use existing public contract authority in DOC-006 and existing design decisions ADR-011/ADR-012. Exact build backend, test runner, test command, and directory layout are implementation-planning decisions because this repository has no SDK package or test command. S0 requires no latency, availability, or cost target; those remain `[UNKNOWN]` for later stages.
- Dependencies/touchpoints: Development-plan components X-01, X-02, K-04, C-01, T-01, T-02, Q-01; DOC-003/DOC-006; configuration and capability supplements; DOC-015; ADR-010/011/012.
- Risks and mitigations: Identity spoofing, mutable/unredacted configuration, a permissive default policy, implicit capability authority, or optional-package imports into core. AC-001 through AC-006 define observable boundary checks; no behavior is claimed until implementation evidence is recorded.
- Open questions (blocking only): None. Detailed build commands and module layout are for `/spec-plan`.

## Decisions
- Locked decisions:
  - T-01 is the core-facing contract/data type defined before C-01; C-01 produces validated immutable T-01 values. This removes the plan’s prerequisite/output cycle.
  - Core-only runtime construction uses a restrictive deny-all policy by default. Explicit host policy may be supplied; omission never grants authority.
  - S0 Q-01 includes package/import-boundary checks, deterministic mocks/IDs/clocks, and core-only configuration contract checks, all offline.
- Related `ADR-*`: ADR-010 (explicit capability lifecycle), ADR-011 (configuration inheritance and non-bypassable policy), ADR-012 (immutable effective configuration and run snapshots). No new ADR is required by these requirements decisions.
