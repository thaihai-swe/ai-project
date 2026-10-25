# Skills and MCP Integration

**Document ID:** DOC-014  
**Version:** 0.2.0  
**Status:** Design baseline — implementation pending  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`


## 1. Skills

Skills package versioned instructions and optional capability manifests. A `SKILL.md` may provide metadata and associated tool references but cannot grant permissions. On-demand reading adds lower-trust instructions and may not override trusted application or system policy.

The Skills Service owns loading, discovery, and version management. Applications select disabled, explicit allowlists, or permitted on-demand discovery. Changes to skill descriptors are pinned to the applicable run configuration.

## 2. MCP integration

MCP tool and resource discovery operates through adapters with explicit server identity, schema version, capability scope, and result provenance. Support stdio and Streamable HTTP; document legacy SSE only as a compatibility integration where needed. MCP descriptors and responses are untrusted until validated against configured allowlists and policy.

## 3. Activation, policy, and lifecycle

Skills and MCP remain optional and independently configurable. Activation uses capability dependency checks. Skills provide instructions, not authority. MCP tool requests pass through the kernel's ordinary Tool Catalog, validation, and mandatory authorization gate. Disabling either subsystem must not disable the core runtime.

## 4. Failure behavior

Malformed skill metadata, MCP schema mutation, transient transport failures, or disconnected servers must produce typed errors rather than silently modifying permissions. Preserve run-pinned descriptor compatibility where required by durability contracts. Enforce tenant separation, trust labels, budgets, and redaction according to the existing core and security specifications.

## 5. Verification

Test forged skill metadata requesting privileged tools, MCP schema spoofing, protocol disconnects and reconnections, unauthorized tool activation, secret redaction, descriptor-version changes, and tenant isolation.

## Review and approval checklist

- [ ] Product owner confirms scope and terminology.
- [ ] Security reviewer checks privileges, data handling and failure modes.
- [ ] API owner checks consistency with DOC-006 and related cross-references.
- [ ] Engineering owner supplies implementation evidence before claiming completion.
- [ ] Document status changes to Approved only after explicit review.
