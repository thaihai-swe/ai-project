# Universal Agent Harness — Complete Product Explanation

Based on the latest updated repository and its reconciled architecture documentation · 25 October 2026

## 1. What is Universal Agent Harness?

Universal Agent Harness is a proposed lightweight, model-agnostic, extensible Python library that provides the reusable execution infrastructure developers need to build AI agents.

Its main purpose is simple:

> Developers should focus on building their AI application's business logic, tools, knowledge and user experience—not repeatedly implementing agent execution loops, tool handling, security, memory integration, recovery and observability.

Think of Universal Agent Harness as the runtime engine underneath an AI agent application.

The developer decides what the application does. Our library provides the infrastructure that makes the application execute reliably, securely and consistently.

Developer's AI application

RAG assistant · Coding assistant · Research agent · Enterprise workflow · Custom agent

Universal Agent Harness

Agent execution

Tool orchestration

Security & approvals

Context & memory

Events & observability

Persistence & recovery

Plugins & adapters

Evaluation & testing

External services and infrastructure

LLMs

Storage

Tools

Systems

### What our product is NOT

This distinction is fundamental to the architecture.

| Our product IS                  | Our product IS NOT                         |
| ------------------------------- | ------------------------------------------ |
| Reusable Python SDK/library     | Standalone AI application                  |
| Generic agent execution runtime | Predefined RAG or coding agent             |
| Model-agnostic orchestration    | LLM model or inference server              |
| Tool execution infrastructure   | Collection of mandatory domain tools       |
| Pluggable capability system     | Full agent management platform             |
| Runtime security enforcement    | Replacement for application authentication |
| Optional durable execution      | Mandatory distributed workflow platform    |
| Evaluation infrastructure       | Guarantee that every AI answer is correct  |

For example, when somebody builds a RAG agent using our library, we do not build the RAG application for them. We provide the execution infrastructure, and the developer connects their own document retrieval, vector database, prompts, knowledge sources and tools.

## 2. Why do we need this product?

Most AI applications encounter the same engineering problems.

Imagine five developers building five different AI applications.

RAG

Coding

Research

DevOps

Workflow

Without Universal Agent Harness

Each team repeatedly develops its own model loop, tool dispatcher, retry handling, event system, authorization controls, context management, execution state and debugging infrastructure.

Result: duplicated engineering, inconsistent security, vendor coupling and difficult maintenance.

With Universal Agent Harness

All five applications can reuse the same kernel and select the optional infrastructure they need.

Our product solves the repeated infrastructure problem. It does not solve every domain-specific reasoning or business problem.

## 3. Product goals

The product vision identifies eight primary goals.

| Goal                    | Meaning                                                           |
| ----------------------- | ----------------------------------------------------------------- |
| Reusable execution      | One agent kernel supporting different applications                |
| Provider portability    | Use different LLM providers through standardized contracts        |
| Safe tool integration   | Validate, authorize and isolate tool actions                      |
| Reliable operations     | Support cancellation, durable execution and recovery              |
| Composable extensions   | Add only the capabilities an application needs                    |
| Transparent execution   | Inspect structured events, traces and run outcomes                |
| Testability             | Test execution behavior using mocks and deterministic fixtures    |
| Reproducible evaluation | Compare quality, security, latency and cost across configurations |

The guiding principle is one generic execution engine, many developer-defined applications.

# 4. Overall architecture and package design

Our product uses three Python packages, with infrastructure adapters as a logical component rather than a mandatory fourth package.

Developer application

Domain logic · User interface · Business workflows · Direct configuration

agent-harness-core

Agent kernel

Execution state machine

Provider and tool contracts

Mandatory security gate

Run commands and events

agent-harness-extensions

Memory and context

Persistence and artifacts

Plugins, skills and MCP

Subagents and approvals

Infrastructure adapters

Infrastructure adapters

Model providers · Databases · Filesystems · Containers · External APIs

agent-harness-evals

Contract testing · Benchmarks · Security evaluation · Comparative experiments · Optional optimization

### Package 1 — `agent-harness-core`

This is the heart of our system. It must remain minimal and independent.

It handles the agent loop, run lifecycle, model interaction, tool coordination, events, cancellation and mandatory execution checks.

A developer should be able to use the core without installing a vector database, MCP integration, semantic memory engine or durable storage backend.

### Package 2 — `agent-harness-extensions`

This contains optional reusable capabilities and concrete integrations.

For example, one application might need memory and SQLite persistence. Another might need MCP and a sandbox. A third might need neither.

The key dependency rule is:

Extensions may depend on core, but core must never depend on extensions.

### Package 3 — `agent-harness-evals`

This provides separate testing and evaluation infrastructure.

It helps developers determine whether an agent behaves correctly and whether a configuration change improves results.

It must not become a mandatory dependency of production agent execution.

### Infrastructure adapters

These connect the abstract contracts to real infrastructure such as LLM APIs, SQLite, object storage, container runtimes or MCP servers.

They are logically separate but can live in the extensions distribution or in optional adapter distributions.

# 5. How an AI agent executes using our library

The most important feature is the agent execution loop.

Imagine a user asks:

> Check my project's latest deployment status and summarize any errors.

The developer has already configured an LLM provider and authorized tools for deployment monitoring and log retrieval.

1

Receive application request

Authenticated principal, user input, configuration and run policy

2

Initialize run and build model context

Instructions, history, authorized tools and context budget

3

Call the configured LLM provider

Receive an answer, streamed output or tool calls

4

Does the model request tools?

Yes

Validate → authorize → approve if needed → execute → record → return to model

No

Complete and return final response

5

Finish run

Emit result and lifecycle events, preserve required run records and release resources

The process can repeat for multiple model and tool turns within configured budgets.

The kernel controls execution; the LLM does not get unrestricted authority to call tools.

# 6. Complete feature explanation

Below are the major capabilities described by the current architecture.

## Feature 1 — Agent Kernel and lifecycle

[Electronics](https://images.openai.com/static-rsc-4/RrOACj6Cy6uobTNgFGMDEwz8zYJHmd3P-sXNPWgjw-U3Cd73ffgJERyCoY7L7eXjXUdn8AmBtQ8_VbN3f-NOyRf-YH6gRwslhr4Bkse8BU1h_Dr_6xMStoPE2yWWjvltx8yoUQ-m-lMkxkXf1rR2hydhTOGKaMaJ6Einz_AKN1_L9holjamNvL_EG4AmwUIo?purpose=inline)

Purpose: Provide one consistent execution engine for any developer-owned agent application.

The kernel owns run creation, model turns, tool execution barriers, lifecycle transitions, event generation, cancellation and completion.

The design defines a 13-state lifecycle, rather than representing every possible situation with a simple `running` boolean.

This matters because a run may be waiting for model output, tools, approval or recovery. Each situation requires different handling.

The kernel also enforces budgets such as model steps, resource use and allowed tool operations.

## Feature 2 — Model provider abstraction

Purpose: Avoid tying the whole library to a single LLM vendor.

Developers supply provider adapters that satisfy common contracts. Provider-specific capabilities are exposed through capability negotiation rather than assuming every model behaves identically.

Examples include text generation, streaming, structured tool calls and differing model features.

The harness should reject unsupported capabilities explicitly instead of silently pretending they are available.

## Feature 3 — Tool registration and execution

Purpose: Enable an LLM to use developer-provided capabilities safely.

A developer might register a tool for searching documents, querying a database, editing a file or calling a banking API.

The execution pipeline includes argument validation, schema handling, policy decisions, effect classification, scheduling, execution and outcome reporting.

Tools are not automatically trusted simply because a model requests them.

## Feature 4 — System prompts and instructions

Purpose: Allow developers to control the agent's behavior without changing the kernel.

Developers can supply system instructions, application-specific rules and optional skill instructions.

The context design distinguishes trusted instructions from user input, retrieved content and tool output. This prevents an untrusted document from legitimately overriding the application's higher-trust instructions.

Mandatory execution security is never delegated solely to prompts.

## Feature 5 — Context and message management

Purpose: Build the right information for each model request.

The design separates canonical message history from the provider-specific message projection sent to the model.

That separation allows context filtering, budgeting, multimodal content conversion, compaction and provider compatibility without corrupting the authoritative history.

For example, a long coding session might contain hundreds of tool messages. The context system can create a smaller model-facing projection while preserving the necessary source records.

## Feature 6 — Memory

Purpose: Support optional longer-term information across runs.

Memory is not the same as context or durable execution state.

| Capability      | Main responsibility                                     |
| --------------- | ------------------------------------------------------- |
| Context         | What the model sees for the current request             |
| Session history | Messages and interactions within a conversation/session |
| Durable journal | What actually occurred during execution                 |
| Memory          | Optional information retrieved or retained across runs  |

A developer can disable semantic memory without disabling conversation history or durable run recovery.

Memory remains subject to tenant scoping, privacy rules and prompt-injection boundaries.

## Feature 7 — Persistence and durable execution

Purpose: Allow appropriate agent runs to survive interruptions.

The system distinguishes two execution modes:

Ephemeral

In-memory execution

Lower infrastructure requirements

No guaranteed crash recovery

Useful for short, interactive tasks

Durable

Journaled execution

Checkpoint and recovery contracts

Ownership leases and fencing

Useful for long-running workflows

Durability does not mean external actions can be repeated safely. If an API request might have succeeded before a crash, the system must report uncertainty or reconcile the outcome rather than blindly retrying.

## Feature 8 — Configuration system

Purpose: Allow developers to enable, disable and customize features without modifying the kernel.

The latest design uses `HarnessConfig` to describe desired behavior and a validated, immutable `EffectiveConfig` to capture the actual configuration bound to a run.

Examples of configurable choices include model providers, tools, instructions, memory, skills, context strategy, persistence and runtime budgets.

Optional capabilities can support `enabled`, `disabled` and `inherit`, where applicable.

The configuration resolver checks dependencies, compatibility, security restrictions and allowed overrides before activation.

## Feature 9 — Plugins and adapters

Purpose: Allow developers to replace or extend implementations.

A plugin may supply a memory backend, tool source, provider integration, persistence adapter or other optional service.

Plugin descriptors describe compatibility, dependencies, permissions and lifecycle behavior.

The system is designed to handle discovery, validation, activation and cleanup. Failed activation must not silently leave partially initialized privileged resources.

Configuration selects behavior; plugins provide implementations. They are complementary mechanisms.

## Feature 10 — Skills

Purpose: Provide reusable task instructions and guidance.

A skill may describe how an agent should approach code review, troubleshooting, documentation or another task.

Skills may be discovered and activated according to the application's configuration.

A critical distinction: loading a skill does not grant new tool permissions. A skill can guide behavior, but the kernel still authorizes actions.

## Feature 11 — MCP integration

Purpose: Connect the harness to tools and resources exposed through the Model Context Protocol.

MCP is an optional integration mechanism, not a replacement for the Tool Catalog or kernel security boundary.

The adapter must translate external tool descriptions, responses and failures into the harness's contracts.

External MCP servers and their outputs remain subject to trust and authorization controls.

## Feature 12 — Subagents

Purpose: Support delegated tasks through bounded child execution.

For instance, a research application might delegate document analysis to a child run while the parent coordinates the overall task.

The architecture specifies delegated identity, scoped permissions, budgets, parent-child relationships and outcome handling.

A subagent must not receive greater privileges than its parent is allowed to delegate.

This is an optional advanced capability, not something every application must use.

## Feature 13 — Human approvals

Purpose: Allow authorized humans to approve sensitive operations before they execute.

For example, reading a public document might require no interactive approval, while deleting a production record might require one.

The approval must bind to the actual operation, arguments, resources and relevant policy context.

Changing an operation after approval must not silently reuse an unrelated authorization.

## Feature 14 — Steering and cancellation

Purpose: Let the application control active execution.

Cancellation requests the run to stop safely, while steering can provide controlled input or direction during supported execution points.

The runtime must handle races—for example, a cancellation arriving while an external tool call is in progress.

It cannot claim an external action was rolled back unless that outcome is actually known.

## Feature 15 — Tool scheduling and concurrency

Purpose: Coordinate multiple tool operations while respecting dependencies and risks.

Some read-only tools may safely execute concurrently. Mutating tools may require serialized execution or shared concurrency keys.

The scheduler considers tool effects, locks, resource conflicts, retries and execution limits.

This differs from application-level workflow scheduling; it primarily protects correctness during runtime tool dispatch.

## Feature 16 — Sandboxing and infrastructure isolation

Purpose: Safely execute potentially untrusted operations using appropriate infrastructure.

The design distinguishes ordinary process execution from genuine sandbox isolation.

A coding agent may need a container or similar isolated execution environment with filesystem, network and resource restrictions.

The developer chooses an appropriate supported adapter. The core enforces the configured requirements rather than assuming that launching a subprocess is automatically safe.

## Feature 17 — Artifacts and provenance

Purpose: Preserve important outputs independently of the model's context window.

Artifacts may include generated files, patches, reports, logs or other outputs.

The architecture captures ownership, access scope, provenance, retention and integrity metadata.

A tool's large output can be stored as an artifact while the model receives only a safe reference or compact summary.

## Feature 18 — Events, streaming and observability

Purpose: Make agent execution visible and auditable.

The library distinguishes authoritative run events from live supplemental observations.

The reconciled design uses `SubscriptionFrame` with event, supplement and gap frame types.

This allows user interfaces and monitoring systems to display live progress while preserving a well-defined authoritative event history.

Observability includes structured logs, traces, metrics, error classifications and redaction requirements.

## Feature 19 — Evaluation and testing

Purpose: Test whether agent runtime behavior and application configurations meet defined expectations.

The evaluation package supports several layers:

- Unit and contract tests for core and adapters.
- Deterministic mocked-provider fixtures.
- Integration and end-to-end evaluations.
- Tool authorization, recovery and fault-injection tests.
- Comparative quality, latency, cost and security measurements.

Evaluations should distinguish problems in the harness from problems in the developer's domain-specific application.

## Feature 20 — Optional Harness Optimization

Purpose: Explore whether controlled configuration changes improve agent results.

The optional optimizer can produce configuration candidates, evaluate them with the existing evaluation infrastructure and return recommendations.

It must not silently change production security policy, automatically alter active runs, or introduce a managed Agent Profile Registry.

The developer remains responsible for adopting recommendations.

This feature is intentionally separate from the mandatory runtime and disabled by default.

# 7. How the features work together

A useful way to understand the entire product is to follow an agent run from configuration to completion.

1. Developer configures the application

   Supplies `HarnessConfig`, a model provider, tools, instructions, runtime budgets, policy and any optional services.
2. Harness resolves the configuration

   Validates dependencies, provider compatibility, permissions and feature settings, producing an immutable `EffectiveConfig`.
3. Application starts a run

   Supplies trusted identity and user input. The runtime establishes run identity and execution state.
4. Context is assembled

   Trusted instructions, conversation history, relevant memory and available tool descriptions are compiled for the model.
5. Model reasoning and tool execution proceed

   The kernel manages model calls, tool validation, authorization, optional approvals, scheduling and bounded iteration.
6. State and events are maintained

   The runtime emits events and, when durability is configured, journals execution state and effects.
7. The run completes, pauses or recovers

   The application receives an outcome, can inspect execution records, and may resume eligible durable runs.
8. Evaluation measures performance separately

   Evals can test behavior, compare configuration candidates and identify regressions.

## 8. What developers actually configure

The latest integration guide describes a straightforward public API direction.

Illustrative design sketch adapted from DOC-017; this is not an implemented or tested SDK example.

```
config = HarnessConfig(    provider=my_provider,    tools=my_tools,    context_builder=my_context_builder,    policy_engine=my_policy,    run_policy=RunPolicy(max_model_steps=10),    profile=RunProfile.EPHEMERAL,)runtime = make_runtime(config)receipt = await runtime.start(    RunInput(        principal=trusted_principal,        session_id=None,        user_content="Analyze this document",    ))async for frame in runtime.subscribe(    receipt.run_id,    principal=trusted_principal,):    if frame.kind == "event":        handle_event(frame.event)    elif frame.kind == "supplement":        handle_live_preview(frame.payload)    elif frame.kind == "gap":        handle_recovery(frame)
```

The important idea is that the developer uses public contracts. They should not have to implement their own state machine or understand all of the harness's internal components.

`RunProfile.EPHEMERAL` in this sketch refers to an execution mode, not a managed Agent Profile.

# 9. What can developers build?

The architecture is universal because different applications compose the same underlying kernel with different tools and services.

RAG and knowledge agents

Developers provide document ingestion, search, retrieval and citation capabilities. The harness handles execution, context, tool security and events.

Typical optional capabilities: context, memory, retrieval adapters, evaluations.


Coding agents

Developers provide filesystem, Git, editing and testing tools. The harness coordinates execution, authorization, sandboxing and recovery where configured.

Typical optional capabilities: skills, sandbox, artifacts, MCP, approvals.


Research agents

Developers connect browser, search and source-analysis capabilities. The harness maintains tool boundaries, evidence and run events.

Typical optional capabilities: web tools, subagents, artifacts, provenance.



DevOps and infrastructure agents

Developers supply monitoring, diagnostic and infrastructure APIs. The harness enforces run controls, privileged action approvals and auditability.

Typical optional capabilities: policy adapters, approvals, durable recovery, sandbox.


Enterprise workflow agents

Developers integrate their business APIs, data access and workflow rules. The harness coordinates durable tool execution and approval boundaries.

Typical optional capabilities: journaling, identity scopes, approvals, persistence, reconciliation.

These are downstream applications, not separate agent types that our library implements.

# 10. Why is our architecture flexible?

The flexibility comes from combining three design ideas.

| Concept          | Responsibility                         | Example                                   |
| ---------------- | -------------------------------------- | ----------------------------------------- |
| Kernel           | Enforces common execution behavior     | Run loop, tool gate, cancellation         |
| Configuration    | Selects desired behavior               | Enable memory, select model, set budgets  |
| Plugins/adapters | Supply interchangeable implementations | SQLite versus another persistence backend |

Suppose two applications both need memory. One developer chooses a local memory implementation while another chooses a remote memory service.

Both should use the same memory contract, without changes to the kernel.

If a third application doesn't need memory, it should be able to disable it completely.

This is also why not everything should be made pluggable.

Security invariants, event semantics and lifecycle consistency need stable ownership. Making every internal algorithm interchangeable would increase complexity and weaken the guarantees a reusable runtime should provide.

# 11. Current product maturity and implementation status

The updated ZIP is a documentation and architectural design package. It is not yet an implemented, released Python SDK.

| Area                              | Current status                                     |
| --------------------------------- | -------------------------------------------------- |
| Product vision and scope          | Documented                                         |
| Three-package architecture        | Designed                                           |
| Kernel and state machine          | Specified                                          |
| Public SDK contracts              | Documented and reconciled                          |
| Configuration/plugin architecture | Designed                                           |
| Security and durability rules     | Specified                                          |
| Optional features                 | Designed, with differing implementation priorities |
| Evaluation and optimization       | Designed                                           |
| Implementation roadmap            | Documented                                         |
| Actual library implementation     | Not provided in the repository                     |
| Runtime tests and benchmarks      | Not demonstrated                                   |
| Formal architecture approval      | Still required                                     |

The design is substantial, but an architectural specification and a working runtime are different deliverables.

# 12. The most important architectural principles

These are the principles I would preserve throughout implementation:

1. Library first. Developers own applications and domain behavior.
2. One universal kernel. Do not create separate execution engines for RAG, coding or research.
3. Small core. Advanced capabilities stay optional.
4. Model agnostic. Different providers use explicit capabilities and adapters.
5. Configuration is not implementation. Configuration selects behavior; plugins provide implementations.
6. Security is mandatory. A plugin or user preference must not bypass runtime authorization.
7. Ephemeral execution is lightweight. Durable execution is available when needed.
8. One evaluation infrastructure. Optimization extends evaluation rather than duplicating it.
9. Developer-controlled changes. The library must not silently promote new configurations.
10. Stable public contracts. Internal complexity should not become developer-facing complexity.

## 13. Product direction I recommend

## One kernel. Optional capabilities. Unlimited developer-defined applications.

A reusable infrastructure library, not an agent platform.

Build first

Minimal SDK construction, the agent lifecycle, provider adapters, tool validation and authorization, basic events, run controls and deterministic tests.

Build next

Durable execution, context services, configuration resolution, capability/plugin integration and infrastructure adapters.

Build as optional capabilities

Memory, skills, MCP, subagents, advanced scheduling, artifacts, additional observability integrations and comparative optimization.

The important outcome is not the number of features the library supports. It is whether developers can build a reliable agent application using a small set of clear APIs, without having to recreate complex execution infrastructure.

In one sentence: Universal Agent Harness is designed to be the reusable execution backbone for many different AI applications while keeping domain-specific behavior, infrastructure selection and product decisions under developer control.
