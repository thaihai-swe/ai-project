# Universal Configuration System
**Status:** Normative design specification  
**Owners:** Public API, Extensions, Security and Run State

## Scope
Universal Agent Harness is a **library**, not an agent-type or profile management platform. Its consumers own the application domain and directly pass typed `HarnessConfig` plus optional constrained per-run overrides. Configuration is essential; configuration files, secrets backends, plugins and optimization are optional. No Agent Profile Registry or published-profile lifecycle is required.

## Contracts
- `HarnessConfig`: explicit developer-supplied desired runtime settings and optional features.
- `CapabilityConfig`: `enabled` / `disabled` / `inherit` (where a default/parent exists), settings schema and implementation selection.
- `CapabilityDescriptor`: ID, version, dependencies, conflicts, grants, effects, lifecycle and compatibility.
- `EffectiveConfig`: validated immutable run-bound configuration, selected adapter manifest and canonical digest.
- `ConfigProvenance`: sanitized source and resolution explanation, policy intersection and redacted secret references.
- `ConfigResolutionReport`: deterministic errors, denied capability reasons and accepted fallbacks.

## Resolution order and authority
1. Load trusted host defaults and non-overridable platform/security ceilings.
2. Accept direct developer config; optional configuration-source plugins may supply *input data*, never replace the policy algorithm.
3. Apply authorized, allowlisted per-run overrides.
4. Discover available trusted capability descriptors, resolve dependency closure, conflicts and implementation versions.
5. Validate declared grants and caller/tenant scope; no config option may disable mandatory kernel policy, isolation or authoritative audit semantics.
6. Produce `EffectiveConfig` and manifest; atomically associate them with run identity before provider dispatch or external effects.
7. Activate selected providers via the existing plugin lifecycle. Activation is distinct from successful resolution.
8. Reauthorize sensitive operations at the kernel Tool Dispatch & Policy Gate, including after suspension and delegated execution.

Reject unknown keys, ambiguous providers and incompatible versions with typed errors. Secret values must never be embedded in serialized snapshots. A fallback may be used only if expressly requested and independently authorized.

## Example — developer-owned direct configuration
```yaml
config_schema: uah.harness/v1
model:
  provider: selected-provider
capabilities:
  memory: {state: disabled}
  skills: {state: enabled, settings: {allow: [citation-verification]}}
  subagents: {state: disabled}
  optimization: {state: disabled}
prompt:
  mode: file
  ref: prompts/assistant.md
execution:
  mode: ephemeral
  max_steps: 10
```
This example is **not** a named or managed profile; `prompts/assistant.md` and application choices are owned by the embedding developer.

## Durability, reproducibility and diagnosability
Pin canonical configuration hash, adapter/descriptor versions, prompt content identity and redacted decision provenance for each run; preserve run/session histories separately from opt-in agent memory. Recovery must use compatible pinned dependencies or suspend explicitly. Provider outputs and external world state need controlled fixtures to be deterministically reproducible.

## Acceptance requirements
CFG-AT-01: `disabled` differs from `inherit` when inheritance is applicable.  
CFG-AT-02: untrusted overrides cannot expand grants.  
CFG-AT-03: unknown config/provider IDs fail with typed errors.  
CFG-AT-04: dependency conflicts or cycles fail deterministically.  
CFG-AT-05: semantically equal configs have equal canonical digests.  
CFG-AT-06: no serialized secrets in configs, traces, events or snapshots.  
CFG-AT-07: kernel authorization remains mandatory on every sensitive dispatch.  
CFG-AT-08: provider activation rollback releases all acquired resources.  
CFG-AT-09: no profile ID or registry is required to create a run.  
CFG-AT-10: unavailable pinned adapters fail recovery explicitly.  
CFG-AT-11: explain/validate/simulate interfaces produce redacted, side-effect-safe evidence.
