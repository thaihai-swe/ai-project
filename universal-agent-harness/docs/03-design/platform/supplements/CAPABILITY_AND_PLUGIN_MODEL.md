# Capability and Plugin Model
**Status:** Normative design specification 
**Owner:** Extensions and Plugin System; Public API and Contracts

## Purpose and boundary
Universal Agent Harness is an embeddable, model-agnostic runtime library. RAG, coding, research, and workflow agents are **developer-owned consumers**, not managed agent types. The library does not publish, register, inherit, activate, promote, or roll back agent profiles. Developers instantiate the harness with explicit configuration objects. Optional external configuration files belong to the calling application or a configurable source adapter.

## Capability descriptors
Each provider, adapter, or optional service describes: stable ID, implementation identities and schema identifiers, config schema, dependencies, conflicts, requested permissions/effect classes, compatibility range, supported lifecycle hooks, and resource limits. One capability registry advertises providers and descriptors. It is not a second Tool Catalog, Memory Service, Skills Service, or execution engine.

## Resolution and activation
1. Parse typed developer configuration with strict schema validation.
2. Intersect requested capabilities with trusted caller, platform, and execution-policy constraints.
3. Discover descriptor metadata without executing untrusted plugin initialization.
4. Resolve dependency closure, conflicts and compatible provider implementations deterministically.
5. Build an immutable `EffectiveConfig`, pinned manifest, provenance and safe digest.
6. Activate only authorized selected implementations; health check and unwind resources on partial failure.
7. At dispatch, the kernel independently reauthorizes effectful tool calls; a loaded plugin has no autonomous authority.

Fail closed on missing providers, ambiguous selection, incompatibility, invalid schemas or denied grants. Application-controlled fallback must be explicitly declared and separately validated. Disabling memory never disables session history or durable journaling. Skills may suggest tools but cannot grant their permissions.

## Configuration and lifecycle
Optional capabilities accept `enabled`, `disabled` or `inherit` only when a meaningful parent/default scope exists. Direct API configuration does not need a profile identity. An adapter may supply settings from files, environment or secret references, but the **resolved configuration algorithm and policy intersection remain authoritative** and are not freely replaceable plugins. Dynamic prompt selection is resolved and recorded before dispatch; prompt content is not a security authority.

## Compatibility and testing
SDK interfaces, descriptors, adapter identities, event/message formats and persisted journal schemas require explicit compatibility validation. Test deterministic resolution, privilege attenuation, activation rollback, lazy activation, replay compatibility, secret redaction, and no core dependency on extensions/evals. No universal published-profile schema or profile lifecycle is part of the product.
