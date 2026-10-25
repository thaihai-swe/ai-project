# Extension, Capability and Plugin System

**Document ID:** DOC-009  
**Version:** 0.1.0  
**Status:** Draft for review — not approved  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Composition model

An application profile declares provider adapter, optional context/persistence/policy services and a list of capability packs. Installing an extension does not auto-activate it. The runtime receives an immutable resolved manifest per run.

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

`tool_search` and `skill` are optional application-level meta-tools. Search returns bounded descriptors; mounting tools modifies only the requesting run/profile scope. Version and permission changes invalidate provider schema caches as required.

## 5. Isolation and secrets

Capabilities receive scoped service proxies and secrets only via explicit credential injection into approved execution environments. Untrusted plugins belong in process/container isolation, not imported into a privileged interpreter by default.

## 6. Conflict resolution

Duplicate tool identifiers require namespace/version qualification. Cyclic dependencies are rejected with readable diagnostics. A required optional dependency not installed causes an actionable setup error, not hidden fallback to broader authority.

## 7. Conformance

Tests cover empty profile, multiple independent profiles, duplicate tools, dependency cycles, permission refusal, interrupted activation, cleanup and provider schema invalidation.

## Source lineage and claim classification

- **Legacy source-derived:** The three files in `docs/legacy/` document the original pure-Python coroutine loop, provider separation, tool contracts, permissions, context pruning, persistence and planned domain applications. They remain preserved verbatim.
- **Proposed redesign:** Three-layer/three-package boundaries, refined durable execution, tenant-aware policy, provenance and capability composition are architectural recommendations pending explicit approval.
- **Not verified:** Repository source, test output, referenced prior implementation plan and the nineteen ADR files were not supplied. Statements about production readiness, actual completed features and performance are not independently validated.
- **External inspiration:** Pi's small agent core and Google Research Harness²'s evaluation/improvement ideas inform the direction, but exact third-party feature compatibility is not asserted here.

## Review and approval checklist

- [ ] Product owner confirms scope and terminology.
- [ ] Security reviewer checks privileges, data handling and failure modes where relevant.
- [ ] API owner checks consistency with DOC-006 and other cross-references.
- [ ] Engineering owner supplies tests or implementation evidence for claims of completion.
- [ ] Document status changed to Approved only after explicit review.
