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

## 2. Minimal developer-owned agent

```python
# Design sketch reflecting the normative DOC-006 public composition factory.
config = HarnessConfig(
    provider=my_provider,
    tools=empty_tool_registry,
    context_builder=my_context_builder,
    policy_engine=deny_all_policy,
    run_policy=RunPolicy(max_model_steps=2),
    profile=RunProfile.EPHEMERAL,  # execution mode, NOT an agent profile
)
runtime = make_runtime(config)  # canonical synchronous factory; validates before run
receipt = await runtime.start(RunInput(principal=trusted_principal, session_id=None, user_content="Hello"))
async for frame in runtime.subscribe(receipt.run_id, principal=trusted_principal):
    if frame.kind == "event":
        render_event(frame.event)
    elif frame.kind == "supplement":
        render_live_preview(frame.payload)  # never authoritative
    elif frame.kind == "gap":
        snapshot = await runtime.get_run(receipt.run_id, principal=trusted_principal)
        resubscribe_from_snapshot(snapshot)  # caller closes/reopens subscription
```

`trusted_principal` is created by the authenticated host (not the model or library); it is mandatory on `start` and on run reads/subscriptions. No `AgentProfile` or managed registry exists. Applications supply the actual provider, tools, policy, identity and optional services. `start`, `subscribe`, and `get_run` are distinct operations per DOC-006.

## 3. developer-owned RAG acceptance fixture

Install retrieval/search/citation tools and a tenant-scoped document adapter. Retrieve authorized evidence, store source metadata/digests and cite spans. Use bounded model steps and disallow shell or file writes. Retrieval pipeline quality and zero-hallucination claims are application-level evaluation concerns.

## 4. developer-owned coding acceptance fixture

Install workspace read/search/edit/git/test tools through a sandbox-backed execution service. Scope to a workspace/worktree, require approval for high-risk mutations, persist patches and test outcomes, and run cancellation/cleanup checks.

## 5. Enterprise developer-owned workflow acceptance fixture

Install ticket/customer record tools with business scopes and explicit approval. Use idempotency keys, state checkpoints and reconciliation APIs for each external write; a timeout must not be mistaken for failure to commit.

## 6. Research and DevOps application examples

Research uses web/search/browser tools with source provenance, network bounds and untrusted-content barriers. DevOps uses diagnostic/operational tools with environment scopes; production mutations require explicit elevated policy and audit evidence.

## 7. Integration contract checklist

Every app supplies: input schema; tool risk/effects; principal context; allowed resources; provider requirements; budget policy; persistence/retention; logging/redaction; fallback/error UX; and application-specific measurable success criteria.

## Configuration-driven developer applications

RAG, coding, research, DevOps, workflow and custom applications are developer-owned examples using the same unmodified kernel. Each application supplies `HarnessConfig` with model provider, optional instructions, selected tools, memory, skills, MCP, context strategy, execution mode and optional evaluation settings. The platform produces a validated, immutable `EffectiveConfig` for the run; it does **not** publish, inherit or manage agent profiles.

Acceptance fixtures must demonstrate (1) an agent operating with no optional extensions or persistent memory, (2) an application using sandboxed tools under mandatory authorization, and (3) a durable application using approved business APIs, scoped identity, journal and reconciliation. Comparative evaluations compare configuration variants without managed profile lifecycle.

## Review and approval checklist

- [ ] Product owner confirms scope and terminology.
- [ ] Security reviewer checks privileges, data handling and failure modes where relevant.
- [ ] API owner checks consistency with DOC-006 and other cross-references.
- [ ] Engineering owner supplies tests or implementation evidence for claims of completion.
- [ ] Document status changed to Approved only after explicit review.


