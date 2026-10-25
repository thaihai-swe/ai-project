# Implementation Plan

## Metadata
- Feature/profile: `s0-foundation-contracts` / `Complex`
- Spec approved date: 2026-10-25
- Status: `Approved`

## Technical Context

- Language/Version: CPython 3.12+ as the S0 support floor; use the latest stable CPython release (3.15.1 as of 2026-10-25) for local and CI proof in an isolated `uv` virtual environment. This is a planning choice for the new SDK, not a claim about existing SDK metadata.
- Primary Dependencies: No runtime dependencies beyond the standard library in S0. Use `unittest` for offline checks. Proposed package build backend: `setuptools.build_meta` as a build-only dependency; confirm availability in the selected build environment before packaging work.
- Storage/Data: No database or persistence. Configuration snapshots and identity values are in-memory, immutable contracts. Secrets remain opaque references and are excluded from serialized provenance/digests.
- Target Platform: CPython 3.12+; GitHub Actions is the selected S0 CI provider because this repository uses a GitHub remote. The S0 workflow is `.github/workflows/s0-offline.yml`.
- Performance Goals: None for S0; no latency, throughput, or memory claim is specified by the approved spec.
- Key Constraints: Core must import neither extensions nor evals; core-only construction is offline and needs no live provider credential or profile; default policy is restrictive deny-all; IDs/clocks and provider/configuration fakes are injectable for deterministic checks. Provision the selected latest stable CPython through `uv` and run checks in `.venv`; package support remains CPython 3.12+.

## Constraints
- Non-goals: Model execution/streaming, actual tool dispatch, optional capability activation, durable storage/recovery, application examples, external integrations, and S1+ behavior.
- Security/trust boundaries: Host is the authority for `Principal` and tenant claims. User or provider content cannot replace identity. Missing policy resolves to the core deny-all policy; no capability descriptor or configuration setting grants tool authority. Config snapshots and errors redact secret values.
- Preserved behavior: Keep three distribution boundaries (`agent-harness-core`, `agent-harness-extensions`, `agent-harness-evals`), the approved DOC-006 public names/shapes, direct developer-owned `HarnessConfig`, and no managed profile registry. `EffectiveConfig` is one immutable T-01 contract.
- Explicit out of scope: Full C-01 source layering/capability resolution (S4) and C-03 registry (S4).

## Approach

- Interfaces/data flow:
  1. Host constructs the runtime with direct `HarnessConfig`, then supplies the trusted `Principal` in each `RunInput`; runtime construction does not discover/download plugins, load a profile, or call the network.
  2. Core validates base configuration, inserts `DenyAllPolicy` when no explicit host policy is supplied, and materializes immutable T-01 `EffectiveConfig` using one canonical serializer/digest implementation.
  3. Runtime/run identity binds the snapshot to opaque run/session IDs before any later model dispatch or external effect. S0 proves the binding contract without implementing the S1 model loop.
  4. T-02 descriptors declare capability identity, compatibility and dependency metadata. S0 describes these values only: no registry, discovery side effect, activation, or authority grant.
  5. S0 tests consume the public seams with deterministic IDs, clocks and fakes. An AST-based import check and core-only import smoke check verify package isolation without installing extensions/evals.
- Public seams and observed behavior: `make_runtime(config: HarnessConfig) -> AgentRuntime`; canonical runtime methods remain `start(RunInput) -> RunReceipt`, `get_run`, `subscribe`, `steer`, `cancel`, and `resume` as separate typed operations. S0 implements runtime construction and contract types only; operational run execution remains S1. `EffectiveConfig` is immutable, validated, redacted and run-bound. Sources: approved `spec.md`, DOC-006 sections 3–4 and “Configuration and capability public contracts”, and ADR-012.
- Key decisions and trade-offs:
  - **T-01 before C-01:** Put `HarnessConfig`/`EffectiveConfig` contracts and the S0 direct-config materialization in core. C-01’s later full optional-source and capability resolution (S4) remains in extensions and must construct the same core-owned T-01 type. Core owns structural validation, immutability, redaction and canonical digest; extensions must not duplicate those rules.
  - **Policy default:** The core API supplies a restrictive deny-all policy when the host omits a policy implementation. This honors the mandatory policy boundary and core-only construction; explicit host policy is accepted without requiring an extension.
  - **Package layout:** Use independent `packages/` distributions matching the established architecture. Keep test support at repository root so the offline gate can test core without installing optional packages.
  - **CI:** Implement one vendor-neutral test command first, then invoke it from a new GitHub Actions workflow. The GitHub remote is observed; selecting Actions is a reversible S0 design choice, not an existing workflow claim.
- Files/components and dependency direction:

| Planned path | Responsibility / seam | Dependencies and rationale |
| --- | --- | --- |
| `packages/agent-harness-core/pyproject.toml` | Core distribution metadata; no optional runtime dependencies | Build metadata only; supported Python range must be confirmed before release |
| `packages/agent-harness-core/src/agent_harness_core/__init__.py` | Deliberate stable exports for `make_runtime` and public contracts | Re-exports only; keep implementation in owning modules |
| `packages/agent-harness-core/src/agent_harness_core/api.py` | Canonical factory and runtime protocol; separates command/query/subscription contracts | Depends on core config, identity, policy and error types; no extension/eval imports |
| `packages/agent-harness-core/src/agent_harness_core/identity.py` | Immutable `Principal`, opaque run/session IDs, and injectable ID-source contract | Standard-library value types; principal originates only from the host |
| `packages/agent-harness-core/src/agent_harness_core/configuration.py` | `HarnessConfig`, T-01 `EffectiveConfig`, direct validation/materialization, provenance redaction and canonical digest | Standard library only; single owner of snapshot invariants and canonicalization |
| `packages/agent-harness-core/src/agent_harness_core/capabilities.py` | T-02 descriptor and provider-requirement value contracts | No registry/activation code in S0; descriptive data cannot grant authority |
| `packages/agent-harness-core/src/agent_harness_core/policy.py` | Mandatory policy seam and `DenyAllPolicy` default | Core default has no dependencies; later policy services implement the contract |
| `packages/agent-harness-core/src/agent_harness_core/errors.py` | Public typed configuration/unsupported-capability error contracts used by S0 | Small shared error vocabulary; no transport-specific exceptions |
| `packages/agent-harness-extensions/pyproject.toml` | Optional extension distribution metadata | May depend on core; core never depends on this package |
| `packages/agent-harness-extensions/src/agent_harness_extensions/__init__.py` | Minimal optional package root for boundary checks | No eager discovery or imports; full S4 implementation is out of scope |
| `packages/agent-harness-evals/pyproject.toml` | Optional evaluation distribution metadata | May depend on core and extensions; not imported by runtime |
| `packages/agent-harness-evals/src/agent_harness_evals/__init__.py` | Minimal evaluation package root | No production runtime dependency; test suite remains repository-root owned in S0 |
| `tests/__init__.py`, `tests/unit/__init__.py`, `tests/contracts/__init__.py`, `tests/architecture/__init__.py`, `tests/support/__init__.py` | Standard-library test discovery packages | Empty markers only; no wrapper layer |
| `tests/unit/test_configuration.py` | Validate direct config, T-01 immutability, digest equivalence and redaction | Public config seam; no network or extension imports |
| `tests/unit/test_identity.py` | Verify host identity binding and opaque IDs | Public identity seam; forged content cannot replace host values |
| `tests/unit/test_policy.py` | Verify missing policy yields restrictive deny-all behavior | Mandatory security default; host policy injection remains explicit |
| `tests/contracts/test_public_api.py` | Assert factory/API shapes and distinct command/query/subscription seams | DOC-006 contract; no model-loop implementation required |
| `tests/contracts/test_capabilities.py` | Assert descriptor validation and that declaration alone activates/grants nothing | T-02 contract; no registry required |
| `tests/architecture/test_core_import_boundary.py` | AST-check forbidden imports and smoke-import core with only its source path available | Uses Python standard library; extensions/evals unavailable in the smoke environment |
| `tests/support/deterministic.py` | Shared fixed clock, deterministic ID source, and provider/config fakes | Shared only because these fixtures are reused across S0 checks; no runtime package dependency |
| `tests/run_s0.py` | Run standard-library `unittest` discovery and emit a JSON pass/fail summary | Required for AC-007's machine-readable evidence; no third-party test dependency |
| `.github/workflows/s0-offline.yml` | Invoke the JSON offline gate in GitHub Actions | New workflow for the selected CI host; no existing workflow was found |

  **Dependency direction:** application/tests → core public API; extensions → core contracts; evals/tests → core and optionally extensions. Core imports only the standard library. The optional package roots are not installed for the core-only smoke test. `configuration.py` owns the single canonical T-01 construction/validation behavior; a future extension resolver may choose inputs but calls that implementation instead of reimplementing digest/redaction rules.
- Non-functional considerations: The S0 suite must run without network access or live credentials. Runtime dependencies remain standard-library-only. No performance benchmark is useful before an implemented runtime/workload exists.
- Applied heuristic: `LH-001` (“Task evidence must be observable”) — each S0 module seam has a named contract check and the gate records machine-readable output. `LH-002` is not applicable; this plan is not diagnosing a runtime defect.

## Alternatives Considered

| Option | Depth / seam / blast radius | Chosen? | Why rejected or kept |
| --- | --- | --- | --- |
| Three independent distributions with core-owned contracts and optional outer packages | Deep core factory/config contracts; narrow package seams; import graph can be proven before optional code exists | Yes | Matches the approved architecture and lets S0 prove core-only construction and dependency isolation early. |
| One combined distribution with internal folders for core/extensions/evals | Shallowest initial packaging; broad shared install/import surface | No | Makes optional dependencies and the “core imports neither extensions nor evals” invariant harder to enforce; creates a later package split. |
| Require the extensions resolver for every `EffectiveConfig` | Resolver has one apparent owner; core construction now depends on extensions | No | Violates the approved no-extension core-only acceptance. The S0 direct path materializes the base T-01 value in core; the later extension resolver supplies richer inputs to the same constructor. |

## Complexity Tracking

| Violation / Shortcut | Why Needed | Simpler Alternative Rejected Because |
| --- | --- | --- |
| Three package roots and a root-level contract suite are present before their later-stage functionality | X-02 and AC-006 require packaging/import boundaries to be testable in S0; Q-01 checks must run without optional packages | A single package would weaken the approved boundary; omitting package roots would defer the S0 import check. Keep optional roots empty and avoid other scaffolding. |
| One test result runner wraps standard-library `unittest` discovery | AC-007 requires machine-readable output, which the raw discovery command does not emit | A third-party test reporter adds a dependency; raw text cannot satisfy the required result format. Keep the runner limited to discovery, exit status, and JSON summary. |

## Delivery
- Ordered milestone roadmap:
  1. **X-02 package/test skeleton:** Add three package metadata files, core/optional package roots, and standard-library test layout targeting CPython 3.12+. **Proof:** inspect package metadata; core-only import test runs with optional package paths absent.
  2. **X-01 / K-04 public and identity contracts:** Add public exports, API/error types, host-owned principal and opaque IDs. **Proof:** `PYTHONPATH=packages/agent-harness-core/src uv run --no-project --offline --python .venv/bin/python python -m unittest tests.contracts.test_public_api tests.unit.test_identity -v`; forged identity values do not alter host context.
  3. **T-01 / C-01 S0 direct configuration:** Add direct configuration validation, core deny-all default, immutable effective config, run binding, redaction and digest. **Proof:** `PYTHONPATH=packages/agent-harness-core/src uv run --no-project --offline --python .venv/bin/python python -m unittest tests.unit.test_configuration tests.unit.test_policy -v`; invalid config rejects, equal canonical configs hash equally, missing policy denies, and serialized snapshots contain no secret values.
  4. **T-02 and Q-01 offline gate:** Add descriptor contract tests and the package import guard; wire the same command to the confirmed CI host. **Proof:** `PYTHONPATH=packages/agent-harness-core/src uv run --no-project --offline --python .venv/bin/python tests/run_s0.py` passes with network disabled, live credentials absent, and extensions/evals unavailable to the core import smoke test; archive its JSON summary.
- Rollback or migration: No data migration. Package paths are new and feature work has not started; remove only newly introduced files if the design is rejected before implementation. Once public contracts ship, use reviewed contract changes rather than silently renaming package or API identifiers.
- Open risks: The CPython 3.12+ and GitHub Actions choices are new S0 design decisions; confirm the selected runner can provision the interpreter and the proposed `setuptools.build_meta` backend without changing runtime dependencies. Runtime/security implementation remains unverified because this repository contains no SDK code; AC-001–AC-006 are the required implementation proof.

Next step: execute `/spec-tasks` to build the executable task graph.
