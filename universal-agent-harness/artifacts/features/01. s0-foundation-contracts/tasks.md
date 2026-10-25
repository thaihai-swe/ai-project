# Tasks

## Metadata

- Feature/profile: `s0-foundation-contracts` / `Complex`
- Plan approved date: 2026-10-25

## Implementation Strategy

- Strategy: MVP-first
- Reason: Establish the package boundary, deliver the developer's core-only construction path, then prove the capability and quality contracts offline. One capability-descriptor task can proceed independently after setup.

## Task Contract

Each task uses a canonical `T-NNN` ID, names its planned paths and covered ACs, and requires observed proof before `task-done`. Each task is targeted at 2–4 hours. The `Proof` text describes expected observations, not results already obtained.

## Tasks

### Phase 1: Setup / Foundational — package boundary

- Goal: Make the three planned distributions visible while keeping a core-only import independent from optional packages.
- Initial observation: No SDK package metadata, source tree, or test suite exists in this repository.
- Completion observation: Core imports with only its source path available; optional package names do not appear in core imports.

- [x] T-001 Core-only package skeleton and import gate
  - Status: Done
  - Covers: `AC-006`, `AC-007`
  - Depends on: None
  - Paths: `packages/agent-harness-core/pyproject.toml`, `packages/agent-harness-core/src/agent_harness_core/__init__.py`, `packages/agent-harness-extensions/pyproject.toml`, `packages/agent-harness-extensions/src/agent_harness_extensions/__init__.py`, `packages/agent-harness-evals/pyproject.toml`, `packages/agent-harness-evals/src/agent_harness_evals/__init__.py`, `tests/__init__.py`, `tests/architecture/__init__.py`, `tests/architecture/test_core_import_boundary.py`, `tests/contracts/__init__.py`, `tests/unit/__init__.py`, `tests/support/__init__.py`.
  - Action: Target CPython 3.12+ with the plan's build-only `setuptools.build_meta` backend, use the latest stable `uv`-managed interpreter in an isolated `.venv`, create only the planned package roots, and add the standard-library core-only import/AST boundary check. Keep runtime dependencies empty.
  - Proof: `PYTHONPATH=packages/agent-harness-core/src uv run --no-project --offline --python .venv/bin/python python -m unittest tests.architecture.test_core_import_boundary -v` passes and core imports without extensions or evals. Package metadata records CPython 3.12+ and the build-only backend.
  - Evidence:
  - Validation evidence: CPython 3.12.14 offline unittest passed both architecture checks (2 tests); parsed all three package metadata files and confirmed requires-python >=3.12, empty runtime dependencies, and setuptools.build_meta.
  - Validation evidence: CPython 3.15.1 uv-venv architecture checks passed; the isolated subprocess blocks and exercises socket denial before importing core, then confirms extensions/evals remain unloaded.

### Phase 2: User Story 1 — construct the core-only foundation (Priority: P1) MVP

- Goal: A developer can construct a runtime from direct configuration with the canonical public seam and restrictive default policy.
- Initial observation: The repository has only proposed API/configuration documents and no runtime factory.
- Completion observation: Core-only construction and public API contract checks pass offline; host identity and effective configuration are bound without model dispatch.



- [x] T-002 Core-only factory and deny-all default
  - Status: Done
  - Covers: `AC-001`, `AC-002`
  - Depends on: `T-001`
  - Paths: `packages/agent-harness-core/src/agent_harness_core/api.py`, `packages/agent-harness-core/src/agent_harness_core/configuration.py`, `packages/agent-harness-core/src/agent_harness_core/policy.py`, `packages/agent-harness-core/src/agent_harness_core/errors.py`, `packages/agent-harness-core/src/agent_harness_core/__init__.py`, `tests/contracts/test_public_api.py`, `tests/unit/test_policy.py`.
  - Action: Provide `make_runtime(HarnessConfig)` and the separate typed runtime method contracts; construct offline with a core policy that denies all effects when the host supplies none. Limit configuration handling here to the smallest valid direct case.
  - Proof: `PYTHONPATH=packages/agent-harness-core/src uv run --no-project --offline --python .venv/bin/python python -m unittest tests.contracts.test_public_api tests.unit.test_policy -v` passes with no provider credentials or network calls; a missing policy resolves to deny-all and the API exposes `start(RunInput) -> RunReceipt` separately from subscription/query/control methods.
  - Evidence:
  - Validation evidence: CPython 3.12.14 offline unittest passed the public API and policy contracts (4 tests); direct HarnessConfig creates a runtime with DenyAllPolicy, the typed API keeps start/query/subscription/control/resume separate, and ephemeral resume raises ResumeUnsupported.
  - Validation evidence: CPython 3.15.1 uv-venv review check passed seven public API/policy tests; PolicyEngine and DenyAllPolicy return typed PolicyDecision values, and RunInput uses tuple text parts plus copied immutable safe-scalar metadata.
  - Validation evidence: CPython 3.15.1 uv-venv check passed nine public API/policy tests; RunInput rejects string-as-capabilities, non-safe metadata values, more than 64 metadata entries, and serialized metadata over 4096 UTF-8 bytes.

- [x] T-003 Host-owned run/session identity
  - Status: Done
  - Covers: `AC-003`, `AC-004`
  - Depends on: `T-002`
  - Paths: `packages/agent-harness-core/src/agent_harness_core/identity.py`, `packages/agent-harness-core/src/agent_harness_core/api.py`, `tests/unit/test_identity.py`, `tests/support/deterministic.py`.
  - Action: Bind trusted `Principal` from each host `RunInput`, assign opaque run/session identifiers through a controllable ID source, and associate the prepared configuration snapshot with that identity before later-stage execution.
  - Proof: `PYTHONPATH=packages/agent-harness-core/src uv run --no-project --offline --python .venv/bin/python python -m unittest tests.unit.test_identity -v` passes; forged user content/metadata leaves principal and tenant unchanged, and repeated fixed IDs/clocks yield repeatable observations.
  - Evidence:
  - Validation evidence: CPython 3.12.14 offline identity unittest passed (2 tests): forged content/metadata did not change the host Principal, fixed ID sources repeated the same opaque run/session IDs, and the prepared configuration snapshot remained bound to RunIdentity.
  - Validation evidence: CPython 3.15.1 uv-venv review check passed both identity tests; RunIdentity accepts only host Principal and EffectiveConfig, binds a config snapshot to its generated run_id, and rejects empty host session IDs.
  - Validation evidence: CPython 3.15.1 uv-venv identity check passed three tests; malformed or empty host subject/tenant claims, string-as-scope input, and non-string attributes reject, while claim mappings are copied and immutable.

- [x] T-004 Immutable effective configuration and validation
  - Status: Done
  - Covers: `AC-004`, `AC-001`
  - Depends on: `T-003`
  - Paths: `packages/agent-harness-core/src/agent_harness_core/configuration.py`, `packages/agent-harness-core/src/agent_harness_core/api.py`, `tests/unit/test_configuration.py`, `tests/unit/test_policy.py`.
  - Action: Finish direct C-01 validation using the core-owned T-01 value: reject invalid input before effects, freeze nested values, produce a canonical digest and redacted provenance, and preserve the run association. Reuse the deny-all default from T-002.
  - Proof: `PYTHONPATH=packages/agent-harness-core/src uv run --no-project --offline --python .venv/bin/python python -m unittest tests.unit.test_configuration tests.unit.test_policy -v` passes for invalid configuration, immutability, equivalent digests, secret redaction, no profile ID, and run binding.
  - Evidence:
  - Validation evidence: CPython 3.12.14 offline configuration/policy unittest passed (5 tests): invalid values reject; nested values are frozen; insertion-order and list/tuple-equivalent inputs hash equally; SecretRef output is redacted; EffectiveConfig has no profile identity and rejects rebinding to a different run.
  - Validation evidence: CPython 3.15.1 uv-venv review check passed five configuration tests. EffectiveConfig freezes and validates direct construction, computes its digest internally, and rejects plaintext values under secret-bearing keys; secret refs remain redacted in serialized output.
  - Validation evidence: CPython 3.15.1 uv-venv configuration check passed five tests; plaintext values under openai_api_key, client_secret, and token are rejected, while SecretRef values serialize redacted.
  - Validation evidence: CPython 3.15.1 uv-venv configuration tests pass; plaintext values and nested containers under credentials, api_key, and camel-case clientSecret reject unless supplied as SecretRef.

### Phase 3: User Story 2 — prove capability contracts and offline quality (Priority: P1) MVP

- Goal: Capability declarations remain data-only and the full S0 suite produces deterministic offline evidence.
- Initial observation: T-02 is documented but no descriptor contract or runnable evaluation gate exists.
- Completion observation: T-02 checks and the full contract suite pass with deterministic fixtures and no network access.





- [x] T-005 [P] Capability descriptor contract without activation
  - Status: Done
  - Covers: `AC-005`
  - Depends on: `T-001`
  - Paths: `packages/agent-harness-core/src/agent_harness_core/capabilities.py`, `tests/contracts/test_capabilities.py`.
  - Action: Define stable descriptor/provider-requirement values and validation for identity, compatibility, and dependencies. The contract must neither initialize an adapter nor authorize a tool. Keep this task off shared `api.py` and `__init__.py` so it is independent of T-002 through T-004.
  - Proof: `PYTHONPATH=packages/agent-harness-core/src uv run --no-project --offline --python .venv/bin/python python -m unittest tests.contracts.test_capabilities -v` passes; descriptor construction has no activation/authorization side effect and requires no registry.
  - Evidence:
  - Validation evidence: CPython 3.12.14 offline capability contract unittest passed (3 tests): descriptors express validated identity/version/capability/dependency/compatibility data, provider requirements remain declarative, invalid IDs/version bounds/self-dependencies reject, and values expose no activation/authorization operation.
  - Validation evidence: CPython 3.15.1 uv-venv review check passed all three capability tests; strings cannot be misread as collections of characters, provider requirements accept only X.Y.Z or MAJOR.x, and malformed descriptor/version inputs reject.
- [x] T-006 Deterministic and network-free S0 contract suite
  - Status: Done
  - Covers: `AC-001`, `AC-002`, `AC-003`, `AC-004`, `AC-005`, `AC-006`, `AC-007`
  - Depends on: `T-004`, `T-005`
  - Paths: `tests/support/deterministic.py`, `tests/contracts/test_public_api.py`, `tests/contracts/test_capabilities.py`, `tests/architecture/test_core_import_boundary.py`, `tests/unit/test_configuration.py`, `tests/unit/test_identity.py`, `tests/unit/test_policy.py`.
  - Action: Reuse deterministic ID/clock/provider/configuration fakes across the S0 checks, make a network attempt fail visibly, and ensure live provider credentials are absent from the fixture.
  - Proof: `PYTHONPATH=packages/agent-harness-core/src uv run --no-project --offline --python .venv/bin/python tests/run_s0.py` passes with network disabled and credentials absent; repeated runs with fixed IDs/clocks report the same contract outcomes.
  - Evidence:
  - Validation evidence: Two CPython 3.12.14 offline runs passed the full discovered suite (17 tests each) with socket denial and an empty provider environment.
  - Validation evidence: Two CPython 3.15.1 uv-venv runs passed the full JSON gate (20 tests each, identical summaries); a shared DeterministicProvider and deterministic_config fixture are consumed by public API contract tests.
  - Validation evidence: Final CPython 3.15.1 uv-venv gate passed 22 tests with OPENAI_API_KEY=probe in the parent process; the runner cleared it, network was disabled, and provider_environment_isolated was true.

### Phase 4: Integration gate — machine-readable result and CI

- Goal: Expose the complete S0 proof through one result command and run it in the selected CI host.
- Initial observation: The local contract suite exists but has no structured result or CI invocation.
- Completion observation: The result runner emits JSON with zero failures and the selected CI workflow invokes the same offline gate.



- [x] T-007 JSON result runner and final public exports
  - Status: Done
  - Covers: `AC-005`, `AC-007`
  - Depends on: `T-006`
  - Paths: `tests/run_s0.py`, `packages/agent-harness-core/src/agent_harness_core/__init__.py`.
  - Action: Use standard-library `unittest` discovery in the planned result runner, emit a JSON summary and matching exit code, and expose the completed capability contracts through the public package root.
  - Proof: `PYTHONPATH=packages/agent-harness-core/src uv run --no-project --offline --python .venv/bin/python tests/run_s0.py` emits a machine-readable JSON summary with zero failures and exits successfully; an injected failing test produces a nonzero exit and JSON failure count.
  - Evidence:
  - Validation evidence: CPython 3.15.1 uv-venv gate passed 20 tests with zero failures; package-root imports expose ContentParts and PolicyDecision; injected failure yields valid JSON with failure_count=1 and exit 1. Network denial and empty environment wrap test discovery/import and execution.
  - Validation evidence: Final CPython 3.15.1 uv-venv gate passed 22 tests with OPENAI_API_KEY=probe in the parent process; the runner cleared it and reported provider_environment_isolated=true. Importing the runner bootstrap left agent_harness_core unloaded before isolation. Injected failure still produced JSON failure_count=1 and exit 1.

- [x] T-008 CI invocation of the S0 offline gate
  - Status: Done
  - Covers: `AC-006`, `AC-007`
  - Depends on: `T-007`
  - Paths: `.github/workflows/s0-offline.yml`.
  - Action: Provision latest stable CPython 3.15.1 and the build backend in an isolated `uv` virtual environment during workflow setup, then invoke the same core-only JSON gate with `uv --offline`, live provider credentials absent, and network access blocked for the test step. The package support floor remains CPython 3.12+. Keep provider-specific setup limited to this workflow.
  - Proof: The same venv-backed offline gate emits zero-failure JSON locally; the workflow uploads `s0-result.json` even on failure and propagates the gate's nonzero exit for test or import-boundary failures.
  - Evidence:
  - Validation evidence: `.github/workflows/s0-offline.yml` parses and configures CPython 3.15.1, venv-local setuptools, offline gate invocation, pipefail, and JSON artifact upload. The CPython 3.15.1 uv-venv gate passed 22 tests with zero failures; injected failure returned exit 1 and failure_count=1. GitHub-hosted CI itself has not run in this workspace.

## Resume Notes

- Next recommended task: None — all eight implementation tasks are done.
- Planning assumptions: CPython 3.12+ is the support floor, latest stable CPython 3.15.1 is the selected local/CI interpreter as of 2026-10-25, and GitHub Actions is the CI provider.
