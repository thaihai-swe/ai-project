# Universal Agent Harness — Architecture-Aligned Module Development Plan

**Purpose:** Plan development directly from the two supplied diagrams. The Product Architecture is the master component inventory; the Internal Architecture explains the two configuration/contract inputs into the core. This is a design plan, not evidence that modules are already implemented.

**Planning rules:** Diagram IDs are fixed labels, **not** build order. Stages S0–S6 show actual dependency-aware build order. Every component begins **Not started**; checkboxes must be marked only after tests pass. No dedicated feature-requirement documents, traceability registry, release/version-management system or reconstructed delivery folder is introduced.

## 1. Two diagrams, one component inventory

| Supplied picture | Primary job | Practical interpretation |
|---|---|---|
| Product Architecture | Defines the entire product and the boxes to track | Master checklist: kernel, platform services, shared config, infrastructure, apps and evaluation |
| Internal Architecture | Shows the run-facing configuration and capability contracts entering the kernel | Use `T-01` and `T-02` as interfaces/data artifacts; they are not extra deployments |

**Differences:** The Product Architecture lists two platform services not drawn in the Internal Architecture: **Approval (P-11)** and **Scheduling (P-12)**. Both remain in the plan. The Internal Architecture separately shows **Resolved Effective Configuration (T-01)** and **Capability Contracts (T-02)**; these are cross-layer contracts/results, not two more runtime services.

**Removed by current product decisions:** `P-08 Subagents` (ADR-014) and `C-02 Agent Profile Registry` (developer-owned `HarnessConfig` replaces a managed registry). Preserve their IDs as retired so the planning spreadsheet/checklists never silently renumber diagram labels. Application owners may compose separate runs themselves; this is not built-in subagent orchestration.

## 2. Build stages — always find the exact diagram component

### S0 — Foundation and contracts

SDK contracts, identity and configuration are usable before any model calls.

- [ ] **X-02 — Repository, CI & Offline Test Harness**
- [ ] **X-01 — Public SDK API & Canonical Types**
- [ ] **K-04 — Run / Session Identity**
- [ ] **C-01 — Configuration Resolver**
- [ ] **T-01 — Resolved Effective Configuration**
- [ ] **T-02 — Capability Contracts**
- [ ] **Q-01 — Evaluation & Quality**

**Stage acceptance:** Create runtime from developer-owned configuration without extensions, network side effects, profiles or provider keys.

### S1 — Working text-only Agent Kernel

A genuine kernel run works with a scripted provider and no domain tools.

- [ ] **K-05 — Typed Events & Streaming**
- [ ] **K-02 — Model Provider Contracts**
- [ ] **I-01 — LLM APIs**
- [ ] **P-01 — Context**
- [ ] **K-01 — Agent Loop & State Machine**
- [ ] **K-06 — Steering & Cancellation**
- [ ] **A-06 — Custom**

**Stage acceptance:** Start → subscribe typed events → stream mock-model text → complete; cancellation behaves deterministically.

### S2 — Safe Tool Execution

An agent may call selected tools only through validated and authorized dispatch.

- [ ] **P-05 — Tool Catalog**
- [ ] **P-04 — Security Policy**
- [ ] **K-03 — Tool Dispatch & Policy Gate**
- [ ] **P-12 — Scheduling**
- [ ] **I-03 — Sandbox**
- [ ] **I-06 — External APIs**

**Stage acceptance:** One authorized read-only tool round-trip works; denied, malformed or cross-tenant calls never execute; unsafe effects remain gated.

### S3 — Durable and approval-controlled execution

Add supported crash recovery and controlled effectful actions.

- [ ] **P-03 — Persistence**
- [ ] **I-02 — SQLite / JSONL**
- [ ] **X-03 — Durable Recovery & Reconciliation**
- [ ] **P-11 — Approval**

**Stage acceptance:** Journal records intent before external effect; uncertain outcomes suspend for reconciliation; approval-bound resume is safe.

### S4 — Composable platform services

Optional services become independently activatable and do not change kernel contracts.

- [ ] **C-03 — Capability Registry**
- [ ] **X-04 — Plugin Activation Lifecycle**
- [ ] **C-01 — Configuration Resolver** (continue full resolver)
- [ ] **C-04 — Prompt Management**
- [ ] **P-10 — Compaction**
- [ ] **P-09 — Artifacts**
- [ ] **I-05 — Object Storage**
- [ ] **P-02 — Memory**

**Stage acceptance:** Optional capability selection, conflict checking, rollback, prompts, artifacts, compaction and memory pass isolation tests.

### S5 — Specialist integrations and observability

Skills and MCP integrate through the same tool/security boundaries.

- [ ] **P-06 — Skills**
- [ ] **P-07 — MCP**
- [ ] **I-04 — MCP Servers**
- [ ] **X-05 — Observability & Redaction**

**Stage acceptance:** Skills cannot grant privileges; MCP tools pass mandatory policy; safe telemetry is available.

### S6 — Application examples and full evaluation

Validate the SDK across application types and formal evaluation suites.

- [ ] **A-01 — RAG**
- [ ] **A-02 — Coding**
- [ ] **A-03 — Research**
- [ ] **A-04 — DevOps**
- [ ] **A-05 — Workflow**
- [ ] **Q-01 — Evaluation & Quality** (expand full evaluation)

**Stage acceptance:** All six application scenarios including A-06 use the shared SDK; conformance, security and recovery suites are green.

## 3. Component register — every active box in the Product Architecture

The register is grouped by **diagram location** (not stage), so it can be read alongside either picture. `S0 + S4` means the same logical component is built incrementally, not duplicated.

### Universal Agent Kernel (`agent-harness-core`)

| Component ID and diagram label | Build stage | Depends on | Status |
|---|---|---|---|
| **K-01 — Agent Loop & State Machine** | S1 | K-04, K-05, K-02, P-01, C-01 | ☐ Not started |
| **K-02 — Model Provider Contracts** | S1 | X-01, T-02 | ☐ Not started |
| **K-03 — Tool Dispatch & Policy Gate** | S2 | K-01, P-05, P-04 | ☐ Not started |
| **K-04 — Run / Session Identity** | S0 | X-01 | ☐ Not started |
| **K-05 — Typed Events & Streaming** | S1 | K-04, X-01 | ☐ Not started |
| **K-06 — Steering & Cancellation** | S1 | K-01, K-02, K-05 | ☐ Not started |

### Pluggable Platform Services (`agent-harness-extensions`)

| Component ID and diagram label | Build stage | Depends on | Status |
|---|---|---|---|
| **P-01 — Context** | S1 | K-04, K-02 | ☐ Not started |
| **P-02 — Memory** | S4 | P-01, P-03, P-09 | ☐ Not started |
| **P-03 — Persistence** | S3 | K-04, K-05 | ☐ Not started |
| **P-04 — Security Policy** | S2 | K-04, X-01 | ☐ Not started |
| **P-05 — Tool Catalog** | S2 | K-02, X-01 | ☐ Not started |
| **P-06 — Skills** | S5 | C-03, X-04, P-01, P-04 | ☐ Not started |
| **P-07 — MCP** | S5 | P-05, P-04, C-03, X-04 | ☐ Not started |
| **P-09 — Artifacts** | S4 | P-03, P-04 | ☐ Not started |
| **P-10 — Compaction** | S4 | P-01, K-05 | ☐ Not started |
| **P-11 — Approval** | S3 | K-03, P-03, P-04 | ☐ Not started |
| **P-12 — Scheduling** | S2 | P-05, K-03 | ☐ Not started |

### Shared Configuration Management (within extensions; contracts in core)

| Component ID and diagram label | Build stage | Depends on | Status |
|---|---|---|---|
| **C-01 — Configuration Resolver** | S0 + S4 | X-01, K-04, T-01 | ☐ Not started |
| **C-03 — Capability Registry** | S4 | T-02, C-01 | ☐ Not started |
| **C-04 — Prompt Management** | S4 | P-01, C-01 | ☐ Not started |

### Infrastructure Adapters (implement ports; not a mandatory fourth package)

| Component ID and diagram label | Build stage | Depends on | Status |
|---|---|---|---|
| **I-01 — LLM APIs** | S1 + S2 | K-02 | ☐ Not started |
| **I-02 — SQLite / JSONL** | S3 | P-03 | ☐ Not started |
| **I-03 — Sandbox** | S2 | K-03, P-04 | ☐ Not started |
| **I-04 — MCP Servers** | S5 | P-07 | ☐ Not started |
| **I-05 — Object Storage** | S4 | P-09 | ☐ Not started |
| **I-06 — External APIs** | S2 | K-03, P-04 | ☐ Not started |

### AI Applications (application-owned examples, not SDK internals)

| Component ID and diagram label | Build stage | Depends on | Status |
|---|---|---|---|
| **A-01 — RAG** | S6 | K-01, P-01, P-09 | ☐ Not started |
| **A-02 — Coding** | S6 | K-01, K-03, I-03 | ☐ Not started |
| **A-03 — Research** | S6 | K-01, K-03, I-06 | ☐ Not started |
| **A-04 — DevOps** | S6 | K-03, P-11, I-03 | ☐ Not started |
| **A-05 — Workflow** | S6 | K-01, P-11, P-03 | ☐ Not started |
| **A-06 — Custom** | S1 | K-01, K-02 | ☐ Not started |

### Evaluation & Quality

| Component ID and diagram label | Build stage | Depends on | Status |
|---|---|---|---|
| **Q-01 — Evaluation & Quality** | S0–S6 | X-02 | ☐ Not started |

### Explicit exclusions in the supplied Product Architecture

| Original diagram box | Action | Reason |
|---|---|---|
| P-08 — Subagents | **Retired — do not implement** | Accepted ADR-014 excludes subagent orchestration |
| C-02 — Agent Profile Registry | **Retired — do not implement** | Direct developer-owned `HarnessConfig`; no managed profile lifecycle |

**Inventory check:** 33 active component boxes = 6 kernel + 11 platform + 3 shared configuration + 6 infrastructure + 6 AI applications + 1 evaluation. Plus 2 internal-diagram contracts/results and 5 necessary cross-cutting implementation work items. No component gets dropped merely because it is optional.

## 4. Two Internal Architecture boxes and additional necessary work

| ID and name | Stage | Ownership / why necessary |
|---|---|---|
| **T-01 — Resolved Effective Configuration** | S0 | An immutable result/reference produced by the resolver and pinned to a run. **Not** a separate runtime microservice. |
| **T-02 — Capability Contracts** | S0 | Shared core/provider/tool/capability descriptor interfaces. **Not** an independent registry. |
| **X-01 — Public SDK API & Canonical Types** | S0 | Required support work beneath the kernel: make_runtime(config), start, get_run, subscribe, steer, cancel, resume; typed errors and ports. |
| **X-02 — Repository, CI & Offline Test Harness** | S0 | Required engineering foundation: packaging, import-graph guard, mocks, deterministic IDs/clocks and tests. |
| **X-03 — Durable Recovery & Reconciliation** | S3 | Required behavioral work across the existing agent loop and persistence components: leases, fencing, crash recovery and unknown-effect quarantine. |
| **X-04 — Plugin Activation Lifecycle** | S4 | Necessary extension behavior already described by architecture docs: discover, verify, activate, rollback, quiesce, deactivate. |
| **X-05 — Observability & Redaction** | S5 | Cross-cutting metrics, traces and logs using existing events, without leaking secrets or untrusted identities. |

## 5. What does done mean for every component?

For each active component, track these checks, using the **same ID** in branch names, tickets or checklists. Do not declare a box complete just because its classes exist.

- [ ] Interface / behavior agreed with the diagram and current technical design
- [ ] Dependencies satisfied; no forbidden core → extensions/evals imports
- [ ] Module behavior implemented in its owning package
- [ ] Unit tests + negative/security tests pass offline
- [ ] At least one integration scenario verifies its boundary
- [ ] Developer usage example / public contract updated where relevant
- [ ] Stage acceptance check passed, then mark **Done**

## 6. Per-component implementation and verification cards

### Universal Agent Kernel (`agent-harness-core`)

#### K-01 — Agent Loop & State Machine · S1

- **Build:** Implement the canonical 13-state reducer, then the actual asynchronous run loop; model -> optional tools -> repeat -> terminal outcome.
- **Test / exit:** A mocked text-only run reaches a valid terminal state; invalid transitions and budget exhaustion are rejected.
- **Prerequisite:** K-04, K-05, K-02, P-01, C-01.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### K-02 — Model Provider Contracts · S1

- **Build:** Model-agnostic request/response/stream types, capability negotiation, normalized deltas and mock provider.
- **Test / exit:** Mock-provider contract tests pass; unsupported required capability fails before a call.
- **Prerequisite:** X-01, T-02.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### K-03 — Tool Dispatch & Policy Gate · S2

- **Build:** Strict preflight, enforced authorization before every dispatch, typed outcomes and correlation.
- **Test / exit:** Malformed/unknown/unauthorized tools never run; one authorized safe tool round-trip succeeds.
- **Prerequisite:** K-01, P-05, P-04.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### K-04 — Run / Session Identity · S0

- **Build:** Trusted principal and tenant, run_id, session_id, execution modes, run context and immutable identity.
- **Test / exit:** Provider/tool content cannot spoof identity; IDs and trust boundaries are tested.
- **Prerequisite:** X-01.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### K-05 — Typed Events & Streaming · S1

- **Build:** Authoritative ordered events, live-only supplements, stable IDs, subscriptions and typed gap handling.
- **Test / exit:** Golden event trace is reproducible; durable replay does not treat supplements as events.
- **Prerequisite:** K-04, X-01.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### K-06 — Steering & Cancellation · S1

- **Build:** Safe-boundary steering; cancellation request/acceptance/outcome and propagation to provider/tools.
- **Test / exit:** Cancel during provider streaming without illegal success; steering is applied at safe boundary.
- **Prerequisite:** K-01, K-02, K-05.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

### Pluggable Platform Services (`agent-harness-extensions`)

#### P-01 — Context · S1

- **Build:** Canonical message assembly, history-to-prompt projection, safe role/trust boundaries.
- **Test / exit:** Text-only context builds without retrieval or persistent memory.
- **Prerequisite:** K-04, K-02.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### P-02 — Memory · S4

- **Build:** Optional, scoped long-term memory service and retrieval policies.
- **Test / exit:** Turn memory off without disabling session history or core.
- **Prerequisite:** P-01, P-03, P-09.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### P-03 — Persistence · S3

- **Build:** Journal/checkpoint ports, durable run validation, atomic intent/outcome records.
- **Test / exit:** Durable execution refuses missing journal and persists intent before external effects.
- **Prerequisite:** K-04, K-05.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### P-04 — Security Policy · S2

- **Build:** Trusted-principal-aware policy decisions and effect/resource/scope checks.
- **Test / exit:** Missing/denying policy fails closed; no cross-tenant escalation.
- **Prerequisite:** K-04, X-01.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### P-05 — Tool Catalog · S2

- **Build:** Tool descriptors, typed schemas, scopes, effect categories, registration and discovery.
- **Test / exit:** Unknown tools, bad args and unsafe descriptors are rejected.
- **Prerequisite:** K-02, X-01.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### P-06 — Skills · S5

- **Build:** Optional skill loading, discovery, scoped instructions and trust labels.
- **Test / exit:** Skill text never grants tools or supersedes policy.
- **Prerequisite:** C-03, X-04, P-01, P-04.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### P-07 — MCP · S5

- **Build:** Optional MCP integration, discovery, descriptor validation, bounded tool exposure.
- **Test / exit:** MCP tools traverse the same kernel preflight and authorization path.
- **Prerequisite:** P-05, P-04, C-03, X-04.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### P-09 — Artifacts · S4

- **Build:** Evidence/artifact identity, provenance, tenant isolation and access policies.
- **Test / exit:** Cross-tenant read is denied and provenance is available.
- **Prerequisite:** P-03, P-04.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### P-10 — Compaction · S4

- **Build:** Optional context condensation that preserves authoritative history.
- **Test / exit:** Compaction cannot rewrite past committed events or remove trust labels.
- **Prerequisite:** P-01, K-05.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### P-11 — Approval · S3

- **Build:** Explicit approval requests, durable wait/suspend, exact grant binding, expiry/resume.
- **Test / exit:** Approval expiry denies execution; resumption reauthorizes the exact action.
- **Prerequisite:** K-03, P-03, P-04.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### P-12 — Scheduling · S2

- **Build:** Concurrency controls, resource keys, budgets, fair dispatch and conservative retry.
- **Test / exit:** Conflicting writes serialize; unknown-effect tools are not blindly retried.
- **Prerequisite:** P-05, K-03.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

### Shared Configuration Management (within extensions; contracts in core)

#### C-01 — Configuration Resolver · S0 + S4

- **Build:** First define developer-owned HarnessConfig with minimal core-only validation; later add full resolution of optional capabilities, conflict checks and canonical digest. This is one logical resolver, not two competing registries.
- **Test / exit:** make_runtime works with only core; enabling optional capabilities results in a validated, immutable EffectiveConfig.
- **Prerequisite:** X-01, K-04, T-01.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### C-03 — Capability Registry · S4

- **Build:** Explicit optional-capability descriptors, dependencies, conflicts, selection and scoped activation identity.
- **Test / exit:** Cycles/conflicts fail; installed capabilities do not automatically activate or acquire authority.
- **Prerequisite:** T-02, C-01.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### C-04 — Prompt Management · S4

- **Build:** Optional inline/file/template/dynamic prompt sources, content identity and run-pinned references.
- **Test / exit:** Selected prompt stays stable during a run; secrets do not enter logs or snapshots.
- **Prerequisite:** P-01, C-01.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

### Infrastructure Adapters (implement ports; not a mandatory fourth package)

#### I-01 — LLM APIs · S1 + S2

- **Build:** Start with scripted mock adapter; add a first optional real provider adapter once the text-only kernel is stable.
- **Test / exit:** Same kernel API works with mock and live adapter; core imports no provider SDK.
- **Prerequisite:** K-02.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### I-02 — SQLite / JSONL · S3

- **Build:** Concrete journaling/checkpoint and inspection adapters suitable for initial supported durability scope.
- **Test / exit:** Crash/restart fixtures verify ordered commits, cursors and recovery.
- **Prerequisite:** P-03.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### I-03 — Sandbox · S2

- **Build:** Isolated process/container executor for privileged or effectful tool invocations; least privilege.
- **Test / exit:** Unsafe host execution is not advertised as sandboxed; denied scopes remain denied.
- **Prerequisite:** K-03, P-04.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### I-04 — MCP Servers · S5

- **Build:** Adapter and test fixtures for configured stdio / Streamable HTTP MCP server connections.
- **Test / exit:** Disconnect, schema spoofing and unauthorized tool cases behave safely.
- **Prerequisite:** P-07.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### I-05 — Object Storage · S4

- **Build:** Optional artifact blob/object storage implementation with scoped access controls.
- **Test / exit:** Artifact links are tenant-scoped and content identity is checked.
- **Prerequisite:** P-09.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### I-06 — External APIs · S2

- **Build:** Optional external API tools behind schemas, policy, idempotency/reconciliation rules; start with read-only/mock integrations.
- **Test / exit:** No external write is automatically retried after uncertain outcome.
- **Prerequisite:** K-03, P-04.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

### AI Applications (application-owned examples, not SDK internals)

#### A-01 — RAG · S6

- **Build:** Example application with developer-owned retrieval and optional artifact/provenance adapter.
- **Test / exit:** RAG works without built-in shell/git tools or memory.
- **Prerequisite:** K-01, P-01, P-09.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### A-02 — Coding · S6

- **Build:** Example application with explicit coding tool catalog and sandboxed execution.
- **Test / exit:** Coding tools are never implicitly available in other applications.
- **Prerequisite:** K-01, K-03, I-03.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### A-03 — Research · S6

- **Build:** Example application with scoped external evidence tools.
- **Test / exit:** Every outside result keeps provenance/trust metadata.
- **Prerequisite:** K-01, K-03, I-06.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### A-04 — DevOps · S6

- **Build:** Example operational tools with approval, effect and tenant safety.
- **Test / exit:** Effectful operations require correct policy and durable safety prerequisites.
- **Prerequisite:** K-03, P-11, I-03.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### A-05 — Workflow · S6

- **Build:** Example long-running approval and resumable workflow using SDK runs.
- **Test / exit:** Suspend, resume, expiry and recovery use the same runtime contracts.
- **Prerequisite:** K-01, P-11, P-03.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

#### A-06 — Custom · S1

- **Build:** Smallest developer-owned text-only example, then a template for custom uses.
- **Test / exit:** Works with mock provider and zero tools/extensions.
- **Prerequisite:** K-01, K-02.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

### Evaluation & Quality

#### Q-01 — Evaluation & Quality · S0–S6

- **Build:** Offline tests start from S0; full package adds conformance, fault injection, security fixtures, benchmarks and optional A/B configuration comparisons.
- **Test / exit:** Every stage has passing offline gates; final benchmark outputs document environment and assumptions.
- **Prerequisite:** X-02.
- **Status:** ☐ Not started   ☐ In progress   ☐ Blocked   ☐ Done

## 7. First developer session — exact work checklist

- [ ] X-02: Create Python source/test structure for core, extensions and evals. Enforce core cannot import either optional package.
- [ ] X-01: Define canonical SDK runtime API and typed errors. Do not invent an alternative public `run -> AsyncIterator` interface.
- [ ] K-04: Define principal/tenant trust, run_id, session_id and execution mode; run identity comes from the trusted host.
- [ ] C-01 / T-01: Validate direct HarnessConfig and pin immutable EffectiveConfig for a core-only ephemeral runtime. No managed profiles.
- [ ] T-02: Define minimal capability contracts and provider feature requirements; no registry service is necessary for this first text-only slice.
- [ ] K-05: Build authoritative event envelopes and subscription frames with immutable IDs.
- [ ] K-02 / I-01: Create model provider port and deterministic mock API responses.
- [ ] P-01: Build a minimal canonical-message and context assembler; advanced compaction comes later.
- [ ] K-01: Implement all 13 defined lifecycle states, transition guards and an integrated text-only loop.
- [ ] K-06: Implement cancel/steer, propagated provider cancellation, races and budgets.
- [ ] A-06 / Q-01: Add a runnable zero-tools Custom example and its offline golden trace.

**First end-to-end demonstration:** Host application → direct HarnessConfig → core runtime → mock model provider → ordered typed events → COMPLETED. A second fixture cancels during streaming. No MCP, memory, database, sandbox, tool catalog or real network account is required.

## 8. Package placement and invariants

```text
Application code & examples      A-01...A-06
    |
    v
agent-harness-core              K-01...K-06; X-01; T-01/T-02 contracts
    ^ injected contracts
    |
agent-harness-extensions        P-01...P-12 (P-08 retired); C-01/C-03/C-04; adapters I-01...I-06; X-04
    ^ uses core SDK
    |
agent-harness-evals             Q-01; tests/fixtures/benchmarks
```

The diagram above conveys composition, **not import arrows for calls**. Core defines ports and never imports extensions or evals. Extensions implement injected ports. Apps assemble selected capabilities. Evals tests the others. Infrastructure adapter implementations belong in extensions or optional add-on wheels, not a mandatory fourth package.

**Safety invariants:** No SDK subagent system; no Agent Profile Registry; no tool call bypasses the kernel authorization gate; uncertain external effects are not blindly retried; ephemeral mode has no crash-resume guarantee; durable mode requires journal/recovery dependencies before execution; app-specific tools are never installed by core.

## 9. Suggested monitoring view

Keep one row per component ID with `ID | Diagram Layer | Exact Component Label | Stage | Status | Blockers | Tests Passed | Notes`. The component register above is the canonical list; duplicate it into an issue tracker only if desired. **Never replace component names with implementation subtasks**: e.g. tests for tool validation, policy enforcement and state reducer stay nested under P-05, P-04, K-03 and K-01 as applicable.

### Status legend

**Not started** → **In progress** → **Blocked** (optional) → **Done (tested)**. All components currently remain **Not started** because this ZIP contains documentation rather than verified code.

## 10. Source documents reviewed

- `docs/01-requirements/PRODUCT_REQUIREMENTS.md`
- `docs/02-architecture/PRODUCT_ARCHITECTURE_OVERVIEW.md` and `SYSTEM_ARCHITECTURE.md`
- `docs/03-design/kernel/KERNEL_DESIGN.md`, `PUBLIC_API_AND_CONTRACTS.md`, `RUN_STATE_AND_EVENT_MODEL.md`, `CONTEXT_AND_MESSAGE_MODEL.md`
- `docs/03-design/platform/*` and `docs/03-design/platform/supplements/UNIVERSAL_CONFIGURATION_SYSTEM.md`
- `docs/adr/ADR-014-remove-subagent-capability.md`
