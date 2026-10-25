# Security, Permissions and Governance

**Document ID:** DOC-011  
**Version:** 0.2.0  
**Status:** Design baseline — implementation pending  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Threat model

Threat actors include malicious user input, untrusted retrieved documents, compromised tools/MCP servers, confused-deputy tool calls, hostile code in repositories, malicious plugins and unauthorized tenants. The LLM is not an authorization authority.

## 2. Policy decision contract

Authorize using `principal`, `tenant`, `tool_id`, `action`, `resource`, `environment`, `requested_effect`, `risk`, `capability_scopes` and policy version. Decision states are ALLOW, DENY or REQUIRE_APPROVAL with a bounded lifetime. Default is deny for unrecognized effects.

## 3. Modes versus authority

`plan`, `default`, `auto` are execution UX policies, not security identities. Auto cannot exceed the principal scopes; plan must refuse any action with possible mutation, not merely tools named bash/write/edit. Read-only APIs may still be confidential.

## 4. Filesystem and process escape

Use path containment such as `Path.is_relative_to` after resolving paths, and defend against check/use races with appropriate OS primitives and isolation. Name-based command blocklists do not prevent Python or shell bypass. A POSIX process group controls termination, not confinement.

## 5. Secrets and data handling

Use short-lived scoped credentials and avoid passing host secrets to untrusted commands. Redact event payloads before UI/log publication; retention, encryption and tenant-specific artifact permissions are explicit. Retrieved content is labeled data, not trusted instructions.

## 6. Approval integrity

Approval requests bind to immutable canonical argument/resource digests and a policy version. Any modification requires new approval. Revocation/expiry is checked again before execution.

## 7. Security gates

Mandate cross-tenant access tests, prompt injection attempts via source docs, shell escape attempts, malicious MCP tool metadata, artifact URL tampering, path traversal/symlink race scenarios and secret leak scanning.

## 8. Mandatory non-bypassable security gate

Core performs authorization on every tool invocation. If policy is missing, raises, times out or returns an unrecognized decision, the default is DENY for effectful, unknown or sensitive operations. A narrowly scoped builtin restrictive policy may allow non-sensitive pure functions in ephemeral runs, but arbitrary tools never become permitted merely because no extension is installed.

Trusted caller identity binds principal subject, tenant, scopes and deployment environment. Tool arguments, generated JSON, retrieved evidence, skill files and MCP descriptions are untrusted data and cannot elevate scopes. `auto` mode can only skip interactive confirmation where an independent policy already allows the specific operation.

Approval tokens bind canonical argument digest, tool/version, resource, effect, principal/tenant, policy version and expiration. Re-check before dispatch, and invalidate on argument mutation, identity change, expiry or revocation. Audit/redaction happen before publishing external events; tenant boundary checks are independently enforced in each retrieval/artifact adapter.

Sandbox classification: `HostSubprocessExecutor` is a trusted-host process manager, *not* a sandbox; untrusted programs require isolation that enforces filesystem mounts, network restrictions, resource budgets and credential separation. Shell command blocklists are defense-in-depth only.

## Additional operational invariants

Policy enforcement is a mandatory kernel boundary. Policy decision implementations are pluggable but absent/unavailable decisions fail closed for privileged operations. User principal, tenancy, delegated scopes, data classification and approval provenance derive from authenticated host context, not LLM content. Authorization covers read, write, retrieval, network, persistence and event subscriptions. Approval has exact subject, action, arguments hash, expiration, policy version and single-use semantics unless explicitly scoped otherwise. Provider prompts and retrieved source text have no authority to expand capabilities. Audit logs must redact secrets while preserving decision evidence.
**Threat review:** symlink race, path-prefix confusion, exfiltration via HTTP, tool name confusion, malicious MCP, cross-tenant event replay, sandbox escape, stale approval, secret in tool output.

## Configuration authorization invariants

Configuration grants are an intersection of platform policy, organization restrictions, authenticated principal permissions, developer-selected capability scope and operation-specific policy. Lower-priority settings cannot widen an upper bound. `inherit` is distinct from `disabled`; enable requests require independent authorization and compatible installed capabilities. Optional prompt guardrails may be customized, but policy enforcement, audit requirements for durable runs, tenant isolation and configured sandbox boundaries cannot be disabled through application settings. Resolve before activation and re-authorize every effectful tool call. Optimizers have no permission to rewrite hard security controls or active production runs.

## Configuration authorization boundary
Provider selection and activation are constrained by platform and organization policies; neither lower-level overrides nor pluggable configuration sources may widen grants. The tool dispatch gate re-authorizes every execution independent of a prior successful activation decision. Unknown or incompatible providers fail closed and optional fallbacks require explicit preapproval.

## Run authorization continuity

Trusted principal, tenant and delegation scope are host-provided and cannot be overwritten by model content, skill data, prompt text or plugins. Every tool dispatch and every external-control API (read, subscribe, steer, resume, cancel) rechecks the caller and current policy. Approval binds to the exact operation, arguments digest, resource scope, principal and expiry; revocation invalidates suspended approvals. Delegated subagents receive intersected (never expanded) grants and strictly bounded budgets. Recovery must reauthorize effects without mutating the pinned configuration. No plugin, prompt or configuration setting may disable the core policy gate.
