# Universal Agent Harness — Product Vision and Scope

**Document ID:** DOC-001  
**Version:** 0.1.0  
**Status:** Draft for review — not yet approved  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Next document:** DOC-002, Universal Agent Harness PRD

## 1. Executive summary

Universal Agent Harness is a proposed **model-agnostic, composable execution foundation** for building AI applications that may call tools, access external knowledge, request approvals, and perform bounded or long-running tasks. It supplies shared operational primitives without imposing one application domain or one agent orchestration strategy.

**Product definition (proposed):** A lightweight, extensible runtime providing agent lifecycle management, model/provider interoperability, structured tool execution, policy enforcement integration, typed events, recoverable run semantics, and optional services via stable contracts.

The **core is not itself a RAG platform, coding assistant, or autonomous DevOps solution**. Those are downstream products that assemble and configure its capabilities.

### 1.1 Source basis and design status

**From the three supplied legacy specifications:** Pure Python `asyncio` agent loop, typed event streaming, a rich internal `AgentMessage` separate from provider wire messages, model abstraction, Pydantic tools, steering, cancellation, deterministic mocked providers, permission modes, tool result offload, JSONL/SQLite session designs, dynamic tools, skills, MCP, and subagents are part of the documented existing proposal. The PRD labels a subset as completed in v0.1.0; this document **does not verify their implementation**.

**Proposed redesign:** Split the architecture into Universal Agent Kernel, Pluggable Platform Services, Infrastructure Adapters, with three deliverable Python packages. Make domain tools optional, strengthen capability security, separate context and memory, define durable run recovery, and introduce evidence-driven evaluations.

**Not supplied:** Source code, full test output, the referenced implementation plan, and the 19 ADRs. No code-completion or performance claim is independently certified here.

## 2. Problem statement

Different AI applications repeatedly implement the same essential plumbing: model requests and tool-call iteration, streaming to UIs, tool argument validation, retries and cancellation, run/session persistence, permission checks, context assembly and observability. When this plumbing is deeply bound to a particular domain or high-level orchestration framework, teams pay for duplicated code, inconsistent safety, vendor coupling, and difficult operational debugging.

The harness addresses **execution infrastructure reuse**, not the correctness of any model's reasoning. Domain-specific retrieval quality, code quality, tool safety and business controls remain application responsibilities built atop enforceable platform primitives.

## 3. Product goals

| ID | Goal | Intended observable outcome |
|---|---|---|
| GOAL-001 | Reusable execution kernel | Distinct agent types share one unmodified loop and public runtime API |
| GOAL-002 | Provider portability | Providers can be switched through adapters, with native features exposed through capabilities |
| GOAL-003 | Safe tool integration | Tool execution passes identity-aware policy checks and appropriate isolation |
| GOAL-004 | Durable operations | Interruption and resume have explicit, auditable status and side-effect semantics |
| GOAL-005 | Composable extensions | Optional capabilities do not force unrelated domain dependencies |
| GOAL-006 | Transparent execution | Typed events, traces and recorded outcomes support debugging and audits |
| GOAL-007 | Testability | Core transitions and contracts can be tested offline using mocked providers |
| GOAL-008 | Reproducible evaluation | Behavioral, security, cost and latency changes can be measured comparatively |

Goals will become normative, testable requirements in DOC-002; numerical targets must be justified by a benchmark methodology rather than assumed from the legacy PRD.

## 4. Target audiences

1. **AI application engineers:** implement RAG, research, coding and workflow agents using a common SDK.
2. **Platform engineering teams:** package, secure, deploy and operate reusable agent services.
3. **Enterprise architects and security engineers:** review isolation, trust boundaries, delegated actions and auditability.
4. **AI evaluators and researchers:** compare configurations with deterministic and realistic evaluations.
5. **Framework/library maintainers:** create new tools, provider adapters, storage backends or integrations.

## 5. Representative downstream applications

### 5.1 Retrieval-augmented generation (RAG)

Configure a bounded workflow that uses document retrieval, evidence provenance, citation verification, scoped access controls, and optional answer-quality evaluation. Vector stores, ingestion, chunking and reranking are **application services**, not mandatory core dependencies. "Zero hallucination" is not a guaranteed product capability.

### 5.2 Coding agent

Compose filesystem, Git, search, test execution and sandbox tools. Support inspect–edit–test loops, diff presentation, approval and cancellation. These tools are **not** part of the mandatory kernel baseline.

### 5.3 Research agent

Compose web/browser/search tools, evidence tracking, artifacts and bounded multi-step reasoning. Preserve distinctions between untrusted retrieved content and instructions.

### 5.4 DevOps/SRE agent

Compose monitoring, logs, runbooks, incident artifacts and tightly authorized infrastructure actions. Require explicit permissions and safeguards for production-affecting actions.

### 5.5 Enterprise workflow agent

Compose case retrieval, identity-scoped APIs, human approval, tool idempotency and durable state transitions. Never assume external side effects can be safely replayed.

## 6. Architectural vision

```mermaid
flowchart TB
    A[Application Profiles: RAG / Coding / Research / SRE / Workflow]
    K[Universal Agent Kernel: agent-harness-core]
    P[Pluggable Platform Services: agent-harness-extensions]
    I[Infrastructure Adapters: optional implementations]
    E[Evaluation and Optimization: agent-harness-evals]
    A --> K
    A --> P
    P --> K
    I --> P
    I --> K
    E -. tests .-> K
    E -. tests .-> P
    E -. tests .-> I
```

The drawing represents **composition and dependency toward contracts**, not runtime control flow: providers and service implementations are called through interfaces; no dependency from core to extensions or evals is allowed.

### 6.1 Layer A — Universal Agent Kernel

Ownership: an asynchronous model/tool loop, execution state machine, run identifiers, provider abstraction, tool protocols, canonical messages, typed events, run cancellation/steering, lifecycle extension points, and configuration validation. Kernel should work with **zero registered domain tools**. Where durable state or security behavior is required, core defines the contracts and invokes configured services rather than embedding specific backends.

### 6.2 Layer B — Pluggable Platform Services

Ownership: policy engine integrations, context management and compaction, persistence/checkpoints, memory, artifacts/provenance, tool discovery, skills, MCP, subagent coordination, approval handling, metrics, and execution scheduling/sandbox orchestration. Some services are optional; **security controls required by the chosen execution profile must not be silently disabled merely because extensions are optional**.

### 6.3 Layer C — Infrastructure Adapters

Ownership: concrete network provider transports, SQLite/event backends, container executors, object stores, local filesystems, message brokers, and external tool/MCP services. Infrastructure must satisfy platform or kernel contracts; implementation-specific dependencies stay outside core wherever practical.

### 6.4 Evaluation plane

`agent-harness-evals` owns deterministic test fixtures, contract tests, security tests, task-based evals, paired configuration experiments, and performance measurements. Inspired-by-reference mechanisms such as harness optimization belong here as opt-in experiments; they do **not** modify production policy or auto-promote unchecked changes.

## 7. Package and dependency boundaries

| Distribution | Includes | Explicit exclusion |
|---|---|---|
| `agent-harness-core` | Minimal run loop, shared contracts, event types, provider abstractions, basic validation | Domain tools, database, container runtime, orchestration frameworks, app UI |
| `agent-harness-extensions` | Optional policy/context/store/sandbox/MCP/skills/subagent components and adapters | Mandatory import by core; mandatory activation of all components |
| `agent-harness-evals` | Offline mocks, fixtures, integration/security benchmarks, comparative eval tools | Production runtime critical path; silently changing deployed policies |

**Dependency invariant:** `core` imports neither `extensions` nor `evals`; `extensions` depends on stable `core` contracts; `evals` may test both. Concrete infra adapters may depend on third-party client libraries. Package grouping is conceptual and must be refined in DOC-003 and DOC-006 before declaring stable Python distribution names or import paths.

## 8. Guiding design principles

- **Small, intelligible core:** First-principles asyncio orchestration rather than mandatory high-level agent orchestration frameworks.
- **Composition over forced defaults:** Tools, context strategies and services are selected per application profile.
- **Explicit boundaries:** Application commands, untrusted tool output, model text and privileged instruction are not interchangeable.
- **Enforced permissions:** Authorization depends on identity, tenant/resource scope and operation, not only read/write labels or model prompts.
- **Isolation where it matters:** POSIX sessions/process groups provide cancellation and cleanup, **not a security sandbox**. Untrusted execution requires stronger controls.
- **Data integrity and recoverability:** Authoritative run history, model context and long-term memory have separate contracts.
- **Provider realism:** Provider-native tools, caching and capabilities must be represented transparently; model abstraction does not guarantee identical semantics.
- **Measure rather than assume:** Avoid unsupported universal claims of cost savings, accuracy, guaranteed cache hits or 'zero hallucination'.
- **Compatibility with existing work:** Preserve already designed features until a documented decision replaces them.

## 9. Product scope

### 9.1 In scope at platform level

- Typed asynchronous run lifecycle and event consumption.
- Provider-neutral message/tool interactions with documented provider-specific capability negotiation.
- Tool registration, schema validation, execution dispatch and structured outcomes.
- Policy and approval integration contracts, including denial/error behavior.
- Cancellation, steering, limits, explicit completion/error states.
- Extensible context building, storage and checkpoint interfaces.
- Optional persistence, memory, artifacts, skills, MCP, subagents and execution adapters.
- Offline and comparative evaluation infrastructure with reproducible measurements.
- Public SDK examples demonstrating domain-independent composition.

### 9.2 Out of scope for the base platform

- Shipping a full enterprise RAG ingestion/indexing/search product.
- Providing production incident automation with default privileged credentials.
- A general multi-agent distributed swarm/network scheduler as a kernel primitive.
- Guaranteeing factual correctness of model responses.
- Automatically providing every UI, browser, vector DB or CI/CD integration.
- Automatically deploying or approving prompt/tool/policy changes based solely on eval score.
- Replacing an organization's identity management, authorization system or audit obligations.

### 9.3 Deferred architecture questions

- Which modules must be installed by default versus opt-in.
- Contract for a resumable `Run` (event order, checkpoint timing, idempotency records).
- Which provider features use a common schema versus capability escape hatches.
- How policy identity/tenant context is transmitted without leaking secrets.
- Whether tool and extension discovery require a manifest format or dynamic imports.
- How to version persisted events and cross-version session migrations.

These are intentionally **open** until the owning detailed documents are drafted.

## 10. Security, reliability and data principles

1. **Fail closed on authorization** for privileged actions if policy cannot decide; clearly define trusted offline profiles separately.
2. **Do not treat `setsid()` or a command blocklist as isolation.** Use a strong sandbox for untrusted commands and restrict mounts/network/credentials.
3. **Separate data retention planes:** append-only/auditable execution facts, context payloads optimized for tokens, and user/application memory.
4. **Preserve provenance:** source references and trust labels are portable contracts, independent of any vector DB.
5. **Make side effects explicit:** support idempotency keys where tools allow; ambiguous interrupted actions must require reconciliation before replay.
6. **Scope resources:** tool actions and retrieved documents must obey actor, tenant, capability and resource policy.
7. **Make errors observable:** timeout, cancellation, denied calls, malformed arguments and provider disconnects are structured outcomes.

Detailed threat models, state transitions and enforceable controls will be owned by DOC-007 and DOC-011–013.

## 11. Success criteria and acceptance demonstrations

A product vision is validated by **demonstrations**, not only module counts. Proposed acceptance gates:

| ID | Demonstration | Pass condition (to formalize in DOC-002) |
|---|---|---|
| AC-001 | Minimal agent | An agent can run without Git, Docker, vector DB or domain tools |
| AC-002 | RAG app | Uses retrieval/evidence tools while respecting access scopes; no coding suite dependency |
| AC-003 | Coding app | Performs inspect/edit/test through authorized, isolated executors |
| AC-004 | Workflow app | Recovers from interruption without silently duplicating unknown side effects |
| AC-005 | Provider substitution | Common behavior runs with two providers; semantic differences are surfaced |
| AC-006 | Tool isolation | An attempted unauthorized path/tenant access is denied and audited |
| AC-007 | Deterministic tests | Run state transitions, tool errors and cancellation are testable without paid model APIs |
| AC-008 | Concurrent applications | Runs with disjoint registries/context cannot leak tools, data or tenant authority |
| AC-009 | Eval reproducibility | Results report model, configuration, task, measurement method and uncertainty |
| AC-010 | Extension isolation | Missing optional adapters do not prevent core-only installation/import |

**No numeric latency, savings or tool-accuracy targets are approved here.** Existing PRD benchmark numbers require reproduction before acceptance as release SLAs.

## 12. Product evolution (proposal)

**Foundation:** Freeze vision, requirements, architecture and public contracts; verify current v0.1.0 claims against code.  
**Kernel stabilization:** Enforce run-state, event and tool contract invariants with mock-provider tests.  
**Platform hardening:** Durable recovery, policy enforcement, sandbox separation, context and artifacts.  
**Capability packs:** RAG, coding and workflow reference applications; add optional skills and MCP.  
**Evaluation and optimization:** Paired evaluations and candidate configuration experiments with explicit release approval.

Exact milestones, sequencing and deliverable owners belong to DOC-018 and DOC-019.

## 13. Risks and tradeoffs

| Risk | Impact | Approach |
|---|---|---|
| Overengineering abstractions | Hard-to-use kernel | Keep minimal interfaces and validate with three dissimilar example apps |
| Security claims exceed enforcement | Data leakage or damaging tool execution | Threat modeling, adversarial tests and strong isolation for untrusted execution |
| Resume duplicates side effects | Inconsistent external systems | Durable intent/outcome journal, explicit retry/idempotency classification |
| Overgeneralized providers | Lost native capabilities | Capability negotiation and provider-specific extension points |
| Excessive features in core | Unnecessary dependencies | Composition boundary and core-only install tests |
| Documentation divergence | Contradictory implementation instructions | DOC-000 ownership rules, ADR tracking and approval gating |

## 14. Decision register (draft)

| ID | Decision statement | Status | Owning follow-up |
|---|---|---|---|
| DEC-001 | Three-layer architecture | Agreed direction in conversation; detailed design proposed | DOC-003 |
| DEC-002 | Three packages: core/extensions/evals | Agreed direction; packaging details proposed | DOC-003/DOC-020 |
| DEC-003 | Zero mandatory domain tools | Proposed | DOC-002/DOC-006 |
| DEC-004 | Strongly distinguish process management from sandboxing | Proposed safety invariant | DOC-011/DOC-012 |
| DEC-005 | Durable runs with side-effect semantics | Proposed | DOC-007/DOC-013 |
| DEC-006 | First-principles loop, no mandatory high-level orchestration | Retained from source, scope of dependency bans to review | DOC-004/DOC-005 |
| DEC-007 | Evidence-driven Harness²-style improvement in evals | Proposed | DOC-015 |

Do not assign historic ADR numbers to these decisions until the referenced nineteen ADRs can be reviewed.

## 15. Open questions for later design, not blockers to this vision

- What are the exact stable SDK imports and supported Python versions?
- Are long-running workflows supported in process only, across machines, or both?
- Which security policy failures abort a run versus return structured tool errors?
- How do approval and callback events survive process restart?
- Which pieces of context may be discarded versus retained for audit?
- What does a public extension compatibility contract guarantee?

## 16. Document approval and next step

**Draft acceptance checklist:**

- [x] Defines why the product exists and where its scope ends.
- [x] Preserves applicable source capabilities without certifying unverified implementation.
- [x] Defines all three layers and all three package roles.
- [x] Identifies domain-independent core and optional application capabilities.
- [x] Includes testable demonstrations and security/durability concerns.
- [ ] Product owner reviews and approves DOC-001.

**Next document after approval:** DOC-002, `UNIVERSAL_AGENT_HARNESS_PRD.md`, will translate these goals into normative requirements (`MUST`, `SHOULD`, `MAY`), testable acceptance criteria, capability ownership, milestones and evidence standards.

---

**Source references:** supplied `UNIVERSAL_AGENT_HARNESS_PRD.md` v1.2.0; `SYSTEM_ARCHITECTURE.md` v1.0.0; `SYSTEM_DESIGN.md` v1.0.0 (preserved under `docs/legacy/`). Google Research Harness² and Pi Agent Core served as comparative inspiration in the earlier architecture discussion, not as verification of this product's capabilities.
