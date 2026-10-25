# Extension, Capability and Plugin System

**Document ID:** DOC-009  
**Version:** 0.1.0  
**Status:** Design baseline — implementation pending  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Composition model

A developer-provided `HarnessConfig` declares provider adapter, optional context/persistence/policy services and a list of capability packs. Installing an extension does not auto-activate it. The runtime receives an immutable resolved manifest per run.

## 2. Manifest

```yaml
name: coding-basic
version: 0.1.0
requires_core: ">=0.1,<0.2"
provides:
  tools: [read, edit, grep]
permissions:
  scopes: [workspace.read, workspace.write]
config_schema: coding-basic.schema.json
```
A manifest describes requested scopes; it never grants them. The host must independently authorize requested capabilities.

## 3. Lifecycle

`discover -> verify -> resolve_dependencies -> configure -> activate -> run -> quiesce -> deactivate`. Activation failures roll back newly created resources; shutdown is idempotent. Plugins MUST NOT execute arbitrary code during name-only catalog discovery.

## 4. Tool discovery

`tool_search` and `skill` are optional application-level meta-tools. Search returns bounded descriptors; mounting tools modifies only the requesting run and developer-authorized capability scope. Version and permission changes invalidate provider schema caches as required.

## 5. Isolation and secrets

Capabilities receive scoped service proxies and secrets only via explicit credential injection into approved execution environments. Untrusted plugins belong in process/container isolation, not imported into a privileged interpreter by default.

## 6. Conflict resolution

Duplicate tool identifiers require namespace/version qualification. Cyclic dependencies are rejected with readable diagnostics. A required optional dependency not installed causes an actionable setup error, not hidden fallback to broader authority.

## 7. Conformance

Tests cover empty configuration, multiple independent configurations, duplicate tools, dependency cycles, permission refusal, interrupted activation, cleanup and provider schema invalidation.

## Additional operational invariants

An extension descriptor must have a stable identifier, semantic version, target contract range, requested capabilities, dependency list, scope (`runtime`, `application`, `run`) and activation policy. Registration is side-effect-free; dependency resolution and policy review must complete before activation. Activation is atomic from the application's perspective: failure rolls back mounted tools/services without altering other runs. Hot replacement is disallowed for an active run unless a future version defines state migration. Runtime invocation requires an immutable scoped execution context and cannot register unscoped privileged tools. Deactivation must revoke credentials and await or cancel plugin-owned asynchronous tasks. Unknown extension versions fail closed.
**Negative tests:** cyclic dependency, incompatible core version, duplicate tool names, failure halfway through activation, revoked scope, cross-tenant extension instance reuse.

## Unified configuration resolver and capability management

Configuration management enhances the existing extension system and does not introduce a second tool or skills registry. A single `CapabilityRegistry` references typed providers (tools, skills, memory, plugins, prompts) and their versioned descriptors; the `ToolCatalog` retains ownership of tool discovery and execution metadata, while the `Skills Service` retains ownership of instruction content.

Resolution order: strict schema validation → platform/organization bounds → configuration default resolution with cycle detection → allowed run overrides → dependency/conflict resolution → provider and adapter negotiation → capability grant approval → immutable effective configuration and provenance → activation. Use `inherit`, `enabled`, `disabled`; deny unknown capabilities or unauthorized expansions. Discovery is side-effect-free; activation failure rolls back scoped changes; versions cannot change for an active run.

The library does not own an Agent Profile Registry. Applications supply `HarnessConfig` directly. Prompt sources support inline, file, template and dynamically resolved implementations; authorized prompt content or immutable references and digests are pinned to runs.

## Configuration and plugin integration
Use one shared capability/plugin registry rather than a second registry for tools or skills. Descriptor schemas declare provider identity, version, capabilities, settings schema, permissions, dependencies and compatible interfaces. Configuration resolution selects only registered compatible implementations and produces explicit denied/unsupported diagnostics. Activating a skill never grants privileged tool rights. Plugin implementation loading is independent of developer configuration and subject to lifecycle, authorization, and sandbox rules.

