# Universal Configuration System
**Status:** Adopted design direction; pending implementation verification  
**Owners:** DOC-002, DOC-003, DOC-006, DOC-009, DOC-011, DOC-020  
**Requirement group:** CFG

## 1. Scope
Configuration is a first-class product capability; it does not require optimizer installation. The existing five logical architecture sections, six kernel groups, twelve platform services and six infrastructure categories are preserved. This specification defines capability configuration semantics, not a new kernel loop.

## 2. Configuration layers and precedence
Resolve platform policy and defaults, then organization settings, then application profile, then per-run overrides. A later layer may only change an authorized setting. Security policy acts as an upper bound on all layers, regardless of the textual order of precedence.

Each optional capability declares one of `inherit`, `enabled`, or `disabled`. `inherit` means no change to the parent value; `disabled` explicitly suppresses activation; `enabled` requests activation subject to policy and dependency checks. Features not installed or prohibited cannot be enabled by lower-priority overrides.

## 3. Canonical contract concepts
| Contract | Responsibility |
|---|---|
| `CapabilityDescriptor` | Stable ID, schema version, effect classification, dependencies, conflicts, permission scopes, compatible host versions |
| `CapabilityConfig` | Declared state, typed settings, source layer, optional pinned version |
| `ConfigLayer` | Platform/organization/profile/run settings and precedence metadata |
| `EffectiveConfig` | Resolved, validated immutable run configuration and canonical digest |
| `ConfigProvenance` | Source, overrides, authorization decisions, resolved defaults, schema revisions |
| `ConfigResolutionReport` | Accepted and rejected settings, error codes, version pins and required approvals |

Public shape definitions are proposed contracts to be translated into Pydantic models at implementation time. Unknown keys are rejected by default. Secret values are represented by scoped references, never embedded raw in a persisted configuration.

## 4. Resolution algorithm
1. Parse all layers with strict versioned schemas; reject ambiguous duplicate keys.
2. Validate platform and organization authorization boundaries.
3. Compose profile inheritance with cycle detection and bounded depth.
4. Apply run overrides only from an explicit allowlist.
5. Resolve transitive capability dependencies and conflicts deterministically.
6. Negotiate model, tool, adapter and execution profile support.
7. Authorize final permissions and resources at the enforcement point.
8. Freeze `EffectiveConfig` and record a canonical digest plus provenance.
9. Persist/attach the snapshot to the run before first provider or side-effecting tool dispatch.

**Fail-closed behavior:** missing policy decision, unknown capability, dependency ambiguity, incompatible version or invalid authorization denies activation. A failed optional feature may degrade gracefully only if the application explicitly declares an approved fallback and no security constraint is weakened.

## 5. Configuration example (illustrative)
```yaml
config_schema: uah.agent-profile/v1
profile_id: rag-analyst
version: 1.0.0
inherits: null
capabilities:
  system_prompt:
    state: enabled
    settings: {source: file, ref: prompts/rag-v1.md}
  memory:
    state: disabled
  skills:
    state: enabled
    settings: {allow: [citation-verification]}
  subagents:
    state: disabled
  optimization:
    state: disabled
execution:
  profile: ephemeral
  max_steps: 10
```

## 6. Security invariants
Mandatory authorization, tenant isolation, audit rules for durable execution and sandbox enforcement are never exposed as ordinary disable switches. Behavioral prompt guardrails are configurable; hard authorization is not. Effective grants are the intersection of platform limits, caller identity, profile scopes, adapter scope and operation-specific policy.

## 7. Lifecycle and observability
Config is resolved before run creation/dispatch. Emit scrubbed diagnostics for resolution, capability selection and validation errors. Active durable runs are pinned to immutable snapshots; activation of a new profile version does not modify an existing run. Resume checks pinned versions against available compatible adapters; if incompatible, suspend with a typed error instead of silently substituting behavior.

## 8. Required acceptance scenarios
- CFG-AT-01: `inherit` differs from explicit `disabled`.
- CFG-AT-02: lower-priority override cannot enable denied capability.
- CFG-AT-03: profile inheritance cycles fail with typed errors.
- CFG-AT-04: unknown capability / schema mismatches fail closed.
- CFG-AT-05: conflicting capabilities produce deterministic resolution errors.
- CFG-AT-06: effective config and digest remain stable across equivalent input orderings.
- CFG-AT-07: authorization boundary runs on every tool call even with capability enabled.
- CFG-AT-08: secret references are redacted in event exports, logs and profiles.
- CFG-AT-09: run override allowlist is enforced.
- CFG-AT-10: provider and adapter incompatibility is explicit and typed.
- CFG-AT-11: durable resume uses pinned configuration or safely suspends.
- CFG-AT-12: optional feature fallback does not bypass authorization.

## 9. Non-goals
No requirement for a web configuration console, hosted registry, automatic optimization, or provider-specific configuration SDK in the core. Those remain optional adapters/applications.

## Configuration versus pluggability
The configuration resolver is mandatory platform behavior with a stable interface; configuration sources, validation adapters, profile stores and individual capability implementations may be pluggable through controlled contracts. A disabled capability does not require a provider to load. `enabled` requests a compatible provider but does not imply authorization. The registry advertises availability; the resolver selects compatible versions and freezes the effective state; the kernel enforces policy on every relevant operation. No plugin can replace or disable mandatory kernel authorization, isolation, or audit boundaries.
