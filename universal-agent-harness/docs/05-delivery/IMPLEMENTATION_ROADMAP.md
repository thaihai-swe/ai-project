# DOC-018 — End-to-End Product Implementation Roadmap
**Baseline:** library design baseline v2.2.0 | **Status:** Implementation roadmap, not implemented | **Scope:** core, extensions, evals and reference application validation

## 1. Mission and authority
Deliver the complete Universal Agent Harness in thin, independently verifiable slices. The uploaded DOC-005 (lifecycle), DOC-006 (public API), DOC-007 (durability), DOC-008 (context), DOC-009–014 (platform), DOC-015–017 (quality/applications), ADR-001–014, and DOC-020 (compatibility) remain normative. This roadmap schedules work; it does not silently change public contracts. Where specifications conflict, record a change request and resolve before coding that interface.

## 2. Dependency-driven program roadmap
| Phase | Name | Package focus | Required capabilities and tangible output | Depends on | Exit gate |
|---|---|---|---|---|---|
| P00 | Contract verification & repository baseline | All | Freeze schema IDs, API signatures, wire/event versions, accepted ADRs; project scaffolding & test harness plan | Design baseline | G00 |
| P01 | Typed contracts & model provider foundations | core | Canonical message/content, RunPolicy, principal, ToolDescriptor, errors, event frames; mock provider; provider capability matrix | P00 | G01 |
| P02 | Ephemeral execution kernel | core | 13-state run loop, run ownership, model streaming, termination limits, steering, cancel, subscriptions | P01 | G02 |
| P03 | Secure tool execution | core + extensions | Tool registry, schemas, policy enforcement, approvals, effect classes, scheduler; allow/deny auditing | P02 | G03 |
| P04 | Context composition | core contracts + extensions service | Projection manifest, token budgets, trusted/untrusted labels, compaction, evidence refs, provider adaptation | P01–P03 | G04 |
| P05 | Durable run engine | core ports + extensions persistence | Journal/checkpoint transactions, lease fencing, resumable runs, event replay/gaps, uncertain effects, SQLite WAL adapter | P02–P04 | G05 |
| P06 | Capability resolution and extension lifecycle | extensions | Descriptor registry, deterministic dependency resolution, provider activation, rollback, typed configuration diagnostics | P01–P05 | G06 |
| P07 | Infrastructure and interoperability | extensions | Sandboxes, skills, MCP, memory and storage adapters; contract and compatibility conformance | P06 | G07 |
| P08 | Operational controls | extensions | Telemetry, health diagnostics, incident/rollback procedures | P05–P07 | G08 |
| P09 | Evaluation engineering | evals | Offline fixtures, fuzz/property tests, security attacks, golden trace replay, paired A/B experiments, performance suites | Begins P01; integrated P02–P08 | G09 |
| P10 | Cross-domain reference acceptance | all | Developer-owned RAG, coding, workflow and research/DevOps fixtures validate unchanged kernel; negative cross-tenant tests | P04–P09 | G10 |
| P11 | RC hardening and stable release | all | Versioned wheel artifacts, docs, security assurance, upgrade/migration, compatibility, rollback, release evidence | P10 | G11 |

> These are dependency phases, **not calendar estimates**. Parallel work is allowed when interface and security dependencies are satisfied. P09 begins in P01 and runs continuously. P11 does not imply release approval until evidence exists.

## Configuration and unified-services integration

The existing P00–P11 sequence remains authoritative. Configuration extends—not duplicates—the original platform services.

| Phase | Integrated deliverable | Required evidence |
|---|---|---|
| P00 | Freeze owners and reconcile all duplicate contracts | One source of truth per subsystem |
| P01 | Type `HarnessConfig`, `CapabilityConfig`, `EffectiveConfig` and provenance | schema, inheritance and permission tests |
| P02 | Bind immutable effective configuration to ephemeral runs | runtime mock-provider tests |
| P03 | Configured tool loadout + mandatory policy on every dispatch | denied/unknown tool negative tests |
| P04 | Prompt selection, context strategies and trust protections | context reconstruction and injection tests |
| P05 | Run snapshot digest, journal reference and resume compatibility | crash/recovery with configuration digest change |
| P06 | Resolve configured capabilities and activate adapters with scoped grants and rollback | Descriptor, dependency, isolation and failed-load tests |
| P07 | Integrate sandbox, skills, MCP, memory and storage adapters | Protocol, sandbox, tenancy and compatibility tests |
| P08 | Diagnostics and operational controls | Redaction, health reporting and incident drill evidence |
| P09 | One eval runner with configuration comparison and optional optimizer | paired experiments, held-out regression |
| P10 | RAG/coding/developer-owned workflow acceptance fixtures use identical kernel | cross-configuration integration tests |
| P11 | SDK and configuration compatibility, migrations, rollout, rollback | release compatibility matrix |

## 3. Progressive release targets
- **M0 Contracts Alpha:** P00–P01: importable typed model interfaces, deterministic mock fixtures and schema snapshot evidence.
- **M1 Ephemeral Alpha:** P02–P04: bounded streaming agent capable of policy-gated tools and correct context projections.
- **M2 Durable Beta:** P05: restart/replay, fenced leases, approval survival and uncertain effects with reproducible crash tests.
- **M3 Extension Beta:** P06–P08: plugin activation, sandbox isolation, memory, skills, MCP, telemetry.
- **M4 Product RC:** P09–P10: multi-application compatibility and evaluation evidence.
- **M5 Stable:** P11: compatibility/operational/security gates passed.

## 4. Package responsibility and dependency matrix
| Functional capability | core owns | extensions owns | evals owns |
|---|---|---|---|
| Model | provider port and capability semantics | concrete REST/native adapters | provider contract fixtures |
| Run | state machine, invariants, controls | persistence adapter, lease/storage deployment | crash / race matrix |
| Tool | dispatch and non-bypassable policy checkpoint | concrete policies, tool suites, sandbox adapters | adversarial tests |
| Context | canonical contracts, hooks/invocation boundary | projection, compaction and evidence services | context loss/injection suites |
| Observability | typed emissions | exporters, sampling, retention | tracing assertions and SLO suites |
| Plugins | capability interface and scoped access | plugin loader/catalog and MCP/skills | lifecycle, permission regression |
| Memory/artifacts | reference contracts if required | storage, lifecycle, retrieval, encryption | leakage/provenance and retention tests |
| User interaction | control API, approval semantics | specific UIs/brokers if applicable | approval timeout and replay fixtures |

## 5. Critical path
`P00 → P01 → P02 → P03 → P04 → P05 → P06 → P07 → P08 → P10 → P11`. Evaluation P09 runs across every phase. P04 and elements of P06 can proceed concurrently after stable interfaces are frozen. Do not ship external-effect durability before G05.

## 6. Quality gates (non-negotiable)
| Gate | Evidence required before next dependency unblocks |
|---|---|
| G00 | Requirements-to-ADR crosswalk; no unresolved contract collision; schema-owner signoff recorded |
| G01 | Canonical serialization round-trips; semver/schema snapshots; no framework imports in kernel; deterministic mock |
| G02 | All lifecycle transitions including 13 states exercised; exactly one terminal outcome; cancellation races handled |
| G03 | Denial cannot be bypassed; reauthorization on resume; approval expiry; secret/exfiltration tests |
| G04 | Provider projection reproducible; mandatory instruction preservation; evidence trust and source citation tests |
| G05 | Crash at every journal boundary; fencing epochs; unknown effect not retried; cursor-gap and snapshot tests |
| G06 | Plugin isolation and scope attenuation; incompatible dependency rejection; rollback after failed activation |
| G07 | Untrusted commands tested in real isolation, not setsid alone; protocol compliance and token/permission budgets |
| G08 | Structured tracing, redaction, operational health diagnostics, incident runbook drills |
| G09 | Zero-token CI tests; evaluated baseline vs candidate; security and latency regressions disclosed |
| G10 | Same kernel runs at least RAG, coding and enterprise workflow acceptance fixtures; no core domain import |
| G11 | Release reproducibility, migrations, compatibility checks, SBOM/secret review, rollback exercise |

## 7. Suggested workstreams and staffing roles (not personnel assignments)
Architecture/contracts; kernel runtime; security/policy; data/durability; extensions/adapters; eval/quality; developer experience/release. One owner and one independent reviewer for each gate. Avoid assuming headcount, durations or budget without project-specific evidence.

## 8. Delivery risks and mitigations
| Risk | Why material | Guardrail |
|---|---|---|
| API drift | downstream implementations couple to unstable contracts | schema snapshots and compatibility gate |
| Unsafe host execution | POSIX groups only terminate processes | trusted-only host runner; hardened sandbox for untrusted |
| Side-effect duplication | crashes after dispatch | durable intent, idempotency/reconcile or UNCERTAIN suspension |
| Tenant leakage | agents process retrieved untrusted text | verified principal/scopes, source provenance and policy gate |
| Provider disparities | structured content/stream differ | capability negotiation and explicit unsupported errors |
| Cost/latency creep | tool discovery and compaction add calls | per-run cost envelope and measured benchmarks |
| Design overreach | many features before base loop stable | milestone gates with vertical slices |

## 9. Change control
Any normative interface change requires a tracked decision, affected documents, migration consequence, compatibility review, security review (if relevant), and re-baselined acceptance cases. Completion of planning documents is **not** proof of implementation. Preserve prior milestone evidence, never rewrite histories to imply a test passed.



## Pre-implementation roadmap refinement (ENH-01–10)

P00 / G00 MUST first settle canonical public interfaces, accepted ADR ownership, no-subagents exclusion, exact configuration precedence, extension compatibility and a complete high-risk requirement-to-gate traceability matrix. **M1 Ephemeral Alpha** is the first usable minimal SDK: no database, memory, MCP, Docker or optimization dependencies. The initial supported durable topology at P05 is single-host SQLite WAL only (ADR-007); expansion to distributed workers requires a new accepted decision and separate tests. G06 checks partial plugin activation rollback and structured diagnostics, while G07 includes adapter retention/deletion and isolation semantics. P09 starts early as conformance testing, not as a prerequisite optimizer. Optimizer remains explicitly deferred P2 until the base and durable runtime have stable fixtures. Every phase gate requires a signed human decision dossier; proposed design acceptance does not imply implemented behavior.
