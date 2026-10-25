# Universal Agent Harness — System Architecture

**Document ID:** DOC-003  
**Version:** 0.2.0  
**Status:** Draft for review — not approved  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Architectural constraints

Dependencies flow from application to kernel-defined contracts, and from extension implementations toward those contracts. Core must not import extensions or evals. Infrastructure adapters are optional implementations hosted by extensions or add-on wheels; not a required fourth package.

## 2. Logical topology

```mermaid
flowchart TB
  A[Applications: RAG / Coding / Workflow / Research] --> C[agent-harness-core]
  A --> E[agent-harness-extensions]
  E --> C
  V[agent-harness-evals] --> C
  V -.tests.-> E
  E --> I[Provider / Storage / Sandbox / MCP Adapters]
  I --> X[External systems]
```
Providers have minimal interfaces specified in core; provider clients may ship as opt-in adapters. Side-effecting services are not called implicitly by context transformations.

## 3. Core boundary

Core owns Run/Session identifiers, RunPolicy and ToolContext contracts, typed events, loop scheduling and cancellation, provider request/response normalization, hook invocation and tool execution interface. Core has no knowledge of embedding models, vector stores, filesystem layouts, shell commands, or cloud tenant implementations.

## 4. Service boundary

Extensions own context policies, persistence, policy decision adapters, artifact and memory stores, capabilities/skills, MCP integration, sandbox dispatch, workflow approvals and delegation. Deployment chooses an implementation using dependency injection; an extension is never initialized merely because it is installed.

## 5. Adapter boundary

Adapters implement interfaces for REST/SSE LLM providers, SQLite/JSONL backing stores, process/container executors, object stores and external connectors. Failures return typed errors; adapters MUST NOT assert capabilities they cannot support.

## 6. Runtime data/control flow

```mermaid
sequenceDiagram
 participant App
 participant Core
 participant Policy
 participant Provider
 participant Tool
 participant Journal
 App->>Core: run(input, profile)
 Core->>Journal: persist run start (if configured)
 Core->>Provider: stream(messages, tool schemas)
 Provider-->>Core: text/tool intent
 Core->>Policy: authorize(intent, principal, resource)
 Policy-->>Core: allow/deny/approve
 Core->>Journal: record tool intent and attempt
 Core->>Tool: execute(context)
 Tool-->>Core: result / ambiguous effect
 Core->>Journal: persist outcome
 Core-->>App: ordered events
```

## 7. Key boundaries and invariants

Untrusted source text cannot create permissions. A provider-produced tool call is an intent, not authority. Tools resolve real resources after policy evaluation; defenses against symlink races or runtime escape belong in their executor boundary. Run history is authoritative; pruned model context is derived.

## 8. Package and dependency enforcement

CI runs import graph checks plus a minimal-app test installing only core and core-required dependencies. Extension wheels declare optional extras, and no build-time side effects or connection attempts are allowed.

## 9. Risk register

RISK-A1: accidental coding specialization; RISK-A2: false sandbox assurances; RISK-A3: duplicate side effects on restart; RISK-A4: confused-deputy tool authorization; RISK-A5: provider-specific semantics flattened. Each is addressed in DOC-006, DOC-007, DOC-010, DOC-011 and DOC-012.

## 10. v0.2.0 component ownership and dependencies (proposed)

| Responsibility | Owner of invariant/contract | Pluggable implementation |
|---|---|---|
| Agent loop and transitions | Core | None; application config supplies strategy |
| Run and event identity | Core | Journal stores in extensions |
| Authorization enforcement point | Core | Policy engine service, with restrictive default |
| Tool declaration/preflight | Core | Tool handlers, executors and schedulers |
| Provider capability negotiation | Core | Model provider adapters |
| Context request contract | Core | Context builders, evidence and compaction services |
| Side-effect intent ordering | Core orchestration | Durable journal, reconciliation adapters |
| Isolation requirements | Core declares required properties | Container, VM or trusted-host executor |
| A/B eval control plane | Evals package | Fixtures and optional remote evaluation workers |

**Compile-time dependency direction:** Application -> extensions -> core; evals -> core (and optional extensions). Core must import neither extensions nor evals. Infrastructure adapter implementations implement core/service contracts. **Runtime call direction:** Core may call injected interfaces whose implementations live in extensions; this is dependency inversion, not a reverse package import.

### Required run path

```mermaid
sequenceDiagram
    participant App
    participant Core
    participant Policy
    participant Journal
    participant Executor
    App->>Core: construct AgentConfig and start run
    Core->>Core: bind trusted identity, profile, capabilities
    Core->>Policy: authorize canonical tool intent
    alt denied, missing policy or invalid context
        Policy-->>Core: DENY
        Core-->>App: tool_denied event
    else authorized
        Policy-->>Core: ALLOW or approved grant
        opt durable run
            Core->>Journal: commit intent before dispatch
        end
        Core->>Executor: execute with bounded context and idempotency key
        Executor-->>Core: confirmed result or uncertain outcome
        opt durable run
            Core->>Journal: persist outcome/checkpoint/event
        end
        Core-->>App: ordered run event
    end
```

### Trust boundaries

Trusted caller principal/tenant fields are bound at runtime construction; provider completions, retrieved documents and tool output are untrusted. Policy gate authority cannot be bypassed by hooks, tool registration, dynamic tools, skills, MCP or subagents. A host subprocess group is lifecycle control only, not sandbox isolation. Storage and retrieval enforce tenant checks independently.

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


## Kernel architecture boundary supplement (review pending)

The proposed kernel ownership matrix, inbound dependency rules and explicit excluded domain capabilities are documented in [`../02-kernel/KERNEL_ARCHITECTURE_AND_BOUNDARIES.md`](../02-kernel/KERNEL_ARCHITECTURE_AND_BOUNDARIES.md). It supplements rather than replaces DOC-003 until reviewed and approved.
