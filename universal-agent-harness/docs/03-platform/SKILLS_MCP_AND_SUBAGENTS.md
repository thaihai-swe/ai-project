# Skills, MCP and Subagents

**Document ID:** DOC-014  
**Version:** 0.1.0  
**Status:** Design baseline — implementation pending  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Skills

Skills package versioned instructions and optional capability manifests. A `SKILL.md` may provide a metadata header and associated tools but cannot grant their permissions. On-demand reading only adds content as lower-trust instructions relative to system policy.

## 2. MCP integration

Use MCP tool and resource discovery through a transport adapter with explicit server identity, schema version, capability scope and result provenance. Distinguish stdio and newer Streamable HTTP transports; remote SSE support should be documented as compatibility, not treated as the sole current HTTP design.

## 3. Subagent model

Child runs inherit a bounded policy derived from the parent principal, never more authority than the parent. Each has independent run ID, budget, context and journal; parent receives structured final result and artifact pointers. Parent cancellation propagates unless detach behavior is explicitly authorized.

## 4. Delegation limits

Restrict maximum depth, fanout, token/cost budget and wall time; prevent tool escalation via indirect MCP/skill mounting; forbid cycles and uncontrolled recursive delegation. Concurrent child work on a shared workspace requires resource locks or separate worktrees.

## 5. Failure and reporting

A child failure returns typed status and bounded evidence, not merely an LLM summary. MCP disconnects and untrusted tool descriptions must not crash the run or change policy silently. Sensitive child outputs are filtered by parent visibility scopes.

## 6. Tests

Malicious skill frontmatter requesting privileged tools, MCP schema mutation, transient HTTP failures, leaked parent secrets, budget exhaustion, child cancellation, double resource write and orphan cleanup.

## Unified configurable skill and delegated capabilities

The original Skills Service remains the sole loader, discovery and version-management authority. Applications configure `disabled`, explicit allowlists or permitted on-demand discovery; activation and deactivation follow capability dependency checks. Skills provide instructions and may request tools, but cannot grant any tool scope. Changes to skill and MCP descriptor versions are pinned to a run. MCP servers and subagents inherit only attenuated permissions, with explicit budgets, cancellation propagation and tenant separation. Turning off skills/subagents/MCP must not disable the core runtime.

## Review and approval checklist

- [ ] Product owner confirms scope and terminology.
- [ ] Security reviewer checks privileges, data handling and failure modes where relevant.
- [ ] API owner checks consistency with DOC-006 and other cross-references.
- [ ] Engineering owner supplies tests or implementation evidence for claims of completion.
- [ ] Document status changed to Approved only after explicit review.

## Additional operational invariants

SKILL.md instructions and external MCP metadata are untrusted configuration inputs until origin and permissions are validated. Loading a skill may request capabilities, but cannot grant them. MCP discovery returns descriptors subject to allowlists, trust review and runtime authorization. Each child agent receives a separately scoped identity, bounded token/tool budget and explicit parent-child relationship. Child permissions are a strict subset of parent permissions unless an authenticated independent principal separately authorizes escalation. Cancellation propagates to descendants and unresolved child effects are recorded.
**Negative tests:** recursive spawn limits, forged skill frontmatter, MCP schema mutation, child privilege escalation, orphaned child after parent cancel.
