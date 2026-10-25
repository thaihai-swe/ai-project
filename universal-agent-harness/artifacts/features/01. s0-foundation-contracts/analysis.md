# Research Analysis

## Metadata

- Feature/profile: `s0-foundation-contracts` / `brownfield-map`
- Question and scope: What foundation contracts, dependencies, current implementation evidence, and risks are already established for S0 in `docs/Universal_Agent_Harness_Architecture_Aligned_Development_Plan.md`?
- Current behavior: No Universal Agent Harness SDK runtime is present. S0 exists as an unchecked design plan; source snippets in design docs are explicitly illustrative.
- Evidence sources: S0 plan and component register; README; DOC-003, DOC-006, configuration/capability design, DOC-015, ADR-010/011/012, decision register; repository file/manifest inventory; `skill-enter` and `memory-audit` outputs.
- Observed symptom (bug-diagnosis only): N/A — brownfield mapping.
- Subsystem / public seam (brownfield-map only): S0 foundation: X-01/X-02, K-04, C-01, T-01/T-02, and the initial Q-01 offline evaluation slice.
- Decision question (ambiguity-resolution only): N/A — brownfield mapping.

## Findings

- **Fact:** The development plan defines S0 as X-02 repository/CI/offline test harness, X-01 public API/canonical types, K-04 run/session identity, C-01 configuration resolver, T-01 effective configuration, T-02 capability contracts, and Q-01 evaluation/quality. Its stage acceptance is runtime creation from developer-owned configuration without extensions, network side effects, profiles, or provider keys (`docs/Universal_Agent_Harness_Architecture_Aligned_Development_Plan.md`, “S0 — Foundation and contracts”; sections 4, 6, and 7).
- **Fact:** The plan says all components are Not started and checkboxes are only marked after tests pass. The repository has no proposed SDK source tree or package manifest; README says it is a design repository without SDK source, executable tests, example applications, or deployment packages. No implementation behavior can therefore be verified here.
- **Fact:** DOC-006 is marked “Design-complete for cross-document review” but “not formally approved or implemented”; its Python snippets are illustrative. It defines `HarnessConfig`, host-supplied `Principal`, opaque run/session identifiers, a mandatory policy engine in its config sketch, and the command/query/subscription split (`docs/03-design/kernel/PUBLIC_API_AND_CONTRACTS.md`, sections 1–4). Later sections specify run-bound immutable effective config and canonical `start(RunInput) -> RunReceipt` but state that some message schema and cross-document details remain pending (`DOC-006`, sections 15 and “Configuration and capability public contracts”).
- **Fact:** Configuration design specifies developer-owned `HarnessConfig`, an immutable validated `EffectiveConfig`, capability descriptors, deterministic resolution, redacted provenance, and explicit activation. ADR-011 records layered configuration and narrowing-only grants; ADR-012 pins immutable configuration and adapter identities; both are recorded as accepted design decisions, not implemented behavior (`docs/03-design/platform/supplements/UNIVERSAL_CONFIGURATION_SYSTEM.md`; `docs/03-design/platform/supplements/CAPABILITY_AND_PLUGIN_MODEL.md`; `docs/adr/ADR-011-configuration-inheritance-and-enforcement.md`; `docs/adr/ADR-012-immutable-effective-config-and-run-snapshots.md`).
- **Fact:** T-01 is described as an immutable result/reference produced by the resolver. The component register lists C-01 prerequisites as X-01, K-04, and T-01; the C-01 card says the first increment defines direct `HarnessConfig` with core-only validation and later adds full resolution. The first developer checklist combines C-01/T-01. This leaves unclear whether T-01 means a contract type defined before C-01 or the resolved value produced by C-01 (plan sections 4, 6, and 7).
- **Fact:** T-02 is a shared set of core/provider/tool/capability descriptor interfaces, explicitly not a separate registry. The plan defers the capability registry to S4. The capability model also distinguishes descriptor discovery from activation and says registration is side-effect-free; loading/enabling a capability does not grant tool authority (`plan` sections 4, 6, and 8; `docs/03-design/platform/supplements/CAPABILITY_AND_PLUGIN_MODEL.md`; ADR-010).
- **Fact:** Q-01 spans S0–S6, while its S0 slice is offline test/evaluation infrastructure beginning from X-02. DOC-015 specifies deterministic mocks, contract tests, offline CI/import-boundary gates, and a broader evaluation suite; it is marked implementation pending (`plan` sections 3, 6, and 7; `docs/04-quality/EVALUATION_AND_TEST_STRATEGY.md`).
- **Inference:** S0 is best treated as an incremental core-only foundation: define canonical public and identity/capability types, validate direct developer configuration, pin the initial effective configuration, then grow the resolver for optional capability composition. This follows the stage acceptance and C-01 card, but requirements should make the T-01 contract/producer sequence explicit.
- **Inference:** The design sources are sufficient to write S0 requirements without inventing a second architecture. Preserve the current package direction (core contracts; injected extension implementations; evals may depend on both) and use the plan’s S0 first developer session as the initial scope boundary.
- **Confirmed conclusion:** This research is a documentation and dependency map only. It does not establish implementation status beyond the repository evidence or authorize coding.

## High Risk Paths

- Boundary or dependency: `HarnessConfig` → validation/resolution → immutable `EffectiveConfig`/T-01 → run identity binding → provider or external effect.
- Why it is high risk: inconsistent authority or lifecycle ordering can create mutable run configuration, unintended capability activation, permission expansion, or inconsistent recovery inputs.
- Preserved contract or behavior: caller supplies trusted identity and developer-owned configuration; no managed agent profile registry; optional capabilities are explicit; secrets remain references/redacted; core depends on contracts rather than importing extensions or evals (README; DOC-003/DOC-006; ADR-011/012).
- Security-sensitive paths: principal/tenant binding in K-04; config override and grant narrowing; capability descriptor trust and activation lifecycle; secret redaction; dependency/import boundaries (DOC-006 sections 3, 14, and 15; configuration supplement; ADR-010/011/012).
- Boundary or dependency: X-02 offline harness → Q-01 checks and future package/import gates.
- Why it is high risk: without a deterministic, network-free baseline, later conformance and security claims are hard to reproduce; allowing tests to require live provider credentials would violate S0 acceptance.
- Preserved contract or behavior: first demonstration uses direct configuration, a mock provider, zero tools/extensions, ordered typed events, and no provider keys or network calls (plan sections 2 and 7; DOC-015).

## Open Questions

- Blocking question: In S0, is T-01 first a core contract/type that C-01 implements, or is T-01 only the resolved value produced by C-01? The component register currently makes T-01 both a C-01 prerequisite and C-01 output.
- Why it blocks: this changes the dependency graph and implementation sequence for config validation, runtime construction, and K-04 binding.
- Owner: Product/architecture owner; record resolution in S0 requirements or a superseding design decision if architecture scope changes.
- Blocking question: Which exact configuration and policy responsibilities are core-only at S0 versus deferred to extension-based resolution in S4? DOC-006 sketches a mandatory `PolicyEngine` inside `HarnessConfig`, while S0 acceptance says runtime creation works without extensions and C-01 starts with core-only validation.
- Why it blocks: it determines whether minimal runtime construction is possible without extension implementations while retaining the mandatory security contract.
- Owner: Product/security architecture owner.
- Blocking question: What minimum offline checks constitute S0 completion for X-02/Q-01 (e.g., package/import boundary, deterministic IDs/clocks, config conformance)?
- Why it blocks: Q-01 spans every stage, while the S0 acceptance and checkable proof for its first increment need a bounded exit criterion.
- Owner: Maintainers of the S0 plan and evaluation strategy.
- Non-blocking for this map: DOC-006 lists follow-on contract work (for example, full canonical message fields and mapping API scenarios to PRD requirements). Requirements should retain those explicitly as deferred unless they prove necessary for S0.

## Kaizen Countermeasures

- Confirmed cause or strongest conclusion: S0 has no implementation evidence; the only concrete current state is a documentation plan and proposed contracts. The plan also has a C-01/T-01 sequencing ambiguity.
- Recurrence prevention: In the S0 requirements, assign one owner and one producer/consumer direction to each shared contract; mark each source document’s approval status and keep offline acceptance criteria scoped to S0.
- Remaining uncertainty: C-01/T-01 ordering, core-only policy/config boundary, and the minimum X-02/Q-01 gate require owner decisions; no SDK runtime, build, or test behavior was inspected because none is present.

## Recommendation & Next Step

- Single next proving step: `/spec-requirements` should turn the listed S0 components into observable acceptance criteria, first resolving the T-01/C-01 ownership/order and the core-only configuration/security boundary.
- Suggested handoff: `/spec-requirements`
