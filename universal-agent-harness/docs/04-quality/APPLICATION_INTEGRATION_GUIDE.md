# Application Integration Guide

**Document ID:** DOC-017  
**Version:** 0.1.0  
**Status:** Design baseline — implementation pending  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Composition pattern

App creates a `RunPolicy`, model adapter, zero or more Tool instances, optional context builder, persistence, policy engine and event subscribers. No app requires a particular high-level orchestrator. This design does not prescribe a UI.

## 2. Minimal agent

```python
# Proposed API sketch; not runnable until DOC-006 interfaces are implemented.
profile = AgentProfile(
    provider=my_provider,
    tools=[],
    policy=bounded_text_only_policy,
    run_policy=RunPolicy(max_model_steps=2),
)
async for event in runtime.run(RunInput(session_id=None, user_content="Hello"), profile):
    render(event)
```

## 3. RAG profile

Install retrieval/search/citation tools and a tenant-scoped document adapter. Retrieve authorized evidence, store source metadata/digests and cite spans. Use bounded model steps and disallow shell or file writes. Retrieval pipeline quality and zero-hallucination claims are application-level evaluation concerns.

## 4. Coding profile

Install workspace read/search/edit/git/test tools through a sandbox-backed execution service. Scope to a workspace/worktree, require approval for high-risk mutations, persist patches and test outcomes, and run cancellation/cleanup checks.

## 5. Enterprise workflow profile

Install ticket/customer record tools with business scopes and explicit approval. Use idempotency keys, state checkpoints and reconciliation APIs for each external write; a timeout must not be mistaken for failure to commit.

## 6. Research and DevOps profiles

Research uses web/search/browser tools with source provenance, network bounds and untrusted-content barriers. DevOps uses diagnostic/operational tools with environment scopes; production mutations require explicit elevated policy and audit evidence.

## 7. Integration contract checklist

Every app supplies: input schema; tool risk/effects; principal context; allowed resources; provider requirements; budget policy; persistence/retention; logging/redaction; fallback/error UX; and application-specific measurable success criteria.

## Configuration-driven application profiles

RAG, coding, research, DevOps, workflow and custom agents use the same unchanged kernel. Each profile selects a provider, optional system prompt, enabled capabilities (skills, memory, tools, MCP and subagents), context strategy, run mode and optional optimization settings. Profiles may inherit permitted defaults and override only allowlisted settings.

A minimal RAG profile can disable persistent memory, shell tools, subagents and optimization while enabling scoped retrieval. A coding profile can enable sandboxed editing and testing. An enterprise workflow can require durable execution, approvals and journal auditing. Each profile resolves to a pinned `EffectiveConfig` before a run. Provider/tool/memory conformance and profile rollback must be demonstrated without rebuilding the kernel.

## Review and approval checklist

- [ ] Product owner confirms scope and terminology.
- [ ] Security reviewer checks privileges, data handling and failure modes where relevant.
- [ ] API owner checks consistency with DOC-006 and other cross-references.
- [ ] Engineering owner supplies tests or implementation evidence for claims of completion.
- [ ] Document status changed to Approved only after explicit review.


