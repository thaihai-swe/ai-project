# DOC-019 — Complete Implementation Work Breakdown and Verification Plan
**Planning version:** v1.1.0 | **Status:** Ready for engineering estimation; not implemented | **Governed by:** DOC-005–020 and accepted ADR-001–010

## 1. Delivery method
Build vertical slices with mock-provider-first tests. Every implementation ticket MUST contain: ID, phase, package, parent requirements, normative document section, acceptance test IDs, effect/security classification, prerequisites, observability evidence, and reviewer. For implementation details not fixed by a normative contract, record a short ADR before making an irreversible choice.

## 2. Executable work-item backlog (IDs are planning identifiers)
| Work ID | Phase | Component | Specific work | Required verification |
|---|---|---|---|---|
| CORE-001 | P01 | Schemas | Pydantic canonical messages, content blocks, evidence/projection references and versioned errors | round-trip, validation, unknown-field and schema snapshot |
| CORE-002 | P01 | Configuration | RunPolicy, Principal, identity provenance, run/session IDs and immutable config | untrusted identity injection rejected |
| CORE-003 | P01 | Providers | ModelProvider port, capabilities, wire adapters, deterministic mock | provider contract suite and partial-stream tests |
| CORE-004 | P02 | Runtime | State machine (13 states), transition guards, timeout/limits | complete legal/illegal transition matrix |
| CORE-005 | P02 | Events | Persistable vs live-only event frames, ordered subscriptions and finality | reordering, terminal uniqueness, slow consumer |
| CORE-006 | P02 | Control | start/get_run/subscribe/steer/cancel/resume/resolve_approval (resume gated) | concurrent control and cancellation race tests |
| SEC-001 | P03 | Auth | fail-closed policy enforcement at every dispatch | deny-by-default, scope/tenant tests |
| SEC-002 | P03 | Approvals | scoped, expiring approval broker with persistence hooks | expiration, invalid actor, duplicate resolution |
| TOOL-001 | P03 | Tools | tool descriptors, arguments, error/result shape, safe argument parsing | schema validation, ambiguous JSON rejection |
| TOOL-002 | P03 | Scheduler | effect classes, concurrency keys, locks and mutation barriers | conflicting operations never overlap |
| CTX-001 | P04 | Message context | stable projection assembler, prompt hierarchy, history selection | reconstructed projection equivalence |
| CTX-002 | P04 | Budget | model-aware tokens, reserved headroom, overflow policy and caching | deterministic budget boundary matrix |
| CTX-003 | P04 | Evidence | typed trust/provenance, offload handles, pruning and compaction lineage | injection, source preservation, expiry |
| DUR-001 | P05 | Journal | append transaction, checksums, event order and checkpoints | crash fault injection at each commit boundary |
| DUR-002 | P05 | Ownership | lease acquisition, fencing epoch, stale-writer rejection | competing owner and failed heartbeat tests |
| DUR-003 | P05 | Recovery | suspended/abandoned recovery, model-attempt markers, unknown effects | never blind retry non-idempotent action |
| DUR-004 | P05 | Replay | resumable cursor protocol, gap and snapshots, retention | gap, replay, schema migration |
| EXT-001 | P06 | Loader | extension metadata, dependency resolution, compatibility | cycle rejection, incompatible version |
| EXT-002 | P06 | Capability | principal-scoped tool/service grants, activation/teardown | privilege attenuation and failed-load cleanup |
| INF-001 | P07 | Execution | trusted host executor + untrusted container sandbox adapter | mount/network/UID and process cleanup tests |
| INF-002 | P07 | Data | SQLite WAL single-host and artifact store adapters | multi-process serialization and rollback |
| INF-003 | P07 | Interop | MCP stdio + modern streamable HTTP, tool catalog | protocol fixture, disconnect, schema spoofing |
| INF-004 | P07 | Skills | skill discovery, precedence and lazy loading | skill trust/content sanitization |
| INF-005 | P07 | Memory | scoped durable memory, retention and delete semantics | cross-session scope and source expiry |
| EXT-003 | P08 | Subagents | delegated scopes, isolated context and shared budget limits | no escalation, cancellation propagation |
| OPS-001 | P08 | Telemetry | trace/span IDs, redaction, exporter protocols, operational metrics | no secrets in telemetry, correlation |
| OPS-002 | P08 | Runbooks | incident response, maintenance and rollback | tabletop and simulated failure drill |
| EVAL-001 | P01–P09 | Mock and fixtures | offline deterministic provider and tool simulation | zero-token CI |
| EVAL-002 | P02–P09 | Property/fault tests | state-machine fuzzing, injection, crash/race harness | reproducible seeds and counterexamples |
| EVAL-003 | P09 | A/B | paired case runner, cost/tokens latency/quality metrics, isolation | sample-size/reporting and no silent blocked pairs |
| APP-001 | P10 | developer-owned RAG acceptance fixture | indexed evidence/search tool adapters and citations as app-owned services | permission, provenance, abstention fixtures |
| APP-002 | P10 | developer-owned coding acceptance fixture | filesystem/Git/sandbox external tool pack | workspace limits, patch tests |
| APP-003 | P10 | developer-owned workflow acceptance fixture | external action+approval+recovery | controlled side-effect and crash reconciliation |
| APP-004 | P10 | Research/DevOps | optional exploration and triage fixture | narrow scoped tools, no hidden privileges |
| REL-001 | P11 | Packaging | dependency isolation, API compatibility, build artifacts | clean install and reproducible build |
| REL-002 | P11 | Upgrade | journal/event/message migrations, rollback | upgrade/downgrade contract checks |
| REL-003 | P11 | Release | secure defaults, docs, release notes, SBOM and signoff | independent quality/security review |

## 2A. Integrated configuration and subsystem enhancements

The following work items extend the original engines and services. They must not create second tool, memory, skill or evaluation engines.

| Work ID | Phase | Component | Specific work | Required verification |
|---|---|---|---|---|
| CFG-001 | P01 | Configuration contracts | strict tri-state capability config, config layers, provenance and canonical digest | CFG-AT-01/02/06/09 |
| CFG-002 | P02 | Run config binding | immutable effective configuration pinned at start | CONFIG-RUN-001 |
| CAP-001 | P06 | Unified resolver | dependency/conflict resolution, scoped activation and rollback using existing Tool Catalog | CFG-AT-03/04/05/10 |
| CAP-REG-001 | P06 | Capability registry | descriptor discovery, dependency resolution and provider lifecycle; no agent management registry | CAP-AT-01/02 |
| PROMPT-001 | P04/P07 | Prompt management | disabled/default/file/template/dynamic prompt selection with source hash | PROMPT-AT-01/02 |
| MEM-001 | P07 | Memory service enhancement | shared store contract, disabled/session/persistent/external modes, retention | MEM-AT-01/02 |
| SKILL-001 | P07 | Skills enhancement | configuration-selected skills, on-demand activation, non-escalation | CAP-AT-01/02 |
| DUR-CFG-001 | P05 | Run provenance | pinned effective config digest, adapter/version compatibility on resume | RUN-AT-01 |
| EVAL-CFG-001 | P09 | Unified configuration comparisons | paired configuration benchmarks on existing runner | EVAL-AT-01 |
| OPT-001 | P09 (optional) | Harness optimizer | propose/probe/compare/compose as client of existing eval engine | EVAL-AT-02 |

## 3. Package implementation boundaries
- `agent-harness-core` owns public contracts and orchestration primitives, not SQLite, Git, Docker, document retrieval or model-specific SDKs.
- `agent-harness-extensions` implements adapters, contexts, governance decision policies and external capabilities via core ports; never owns a competing state machine.
- `agent-harness-evals` imports/contracts with core and extensions as test subjects; runtime production packages do not import evals.
- Developer-owned application scenarios are acceptance **scenarios**, not required folders or modules in this documentation release.

## 4. Required test layers
1. **Static/schema:** type compatibility, schemas, forward/backward parsing, dependency direction.
2. **Unit:** each transition, hook, effect classifier, cancellation, authorization, context budget.
3. **Property/fuzz:** malformed event inputs, JSON tool args, concurrent control requests, path encodings.
4. **Integration:** real provider sandbox in non-production environment, SQLite WAL, selected MCP servers.
5. **Recovery/fault injection:** process killed before/after journal write, dispatch, result, checkpoint and event publish.
6. **Security adversarial:** prompt injection, tenant boundary, symlink/TOCTOU, command escape, secrets/telemetry exposure.
7. **Acceptance:** RAG/coding/workflow unchanged-core fixtures, reproducible output requirements.
8. **Operational/performance:** bounded memory, p95 latency, token budget, saturation/backpressure, retention and rollback.

## 5. Traceability rules
Each requirement/ADR shall link to work IDs and an observable test report. Examples: ADR-001→CORE-005/DUR-004; ADR-004→DUR-001/003; ADR-006→SEC-001; ADR-008→CTX-003/APP-001; ADR-010→EXT-001/002. For comprehensive traceability maintain a machine-readable matrix (separate file below). No item is complete solely because code exists.

## 6. Security and recovery invariants
- Never derive Principal or tenant solely from model/tool-generated content.
- Every effectful tool passes a kernel-owned authorization checkpoint, even in AUTO mode.
- Tool intent is committed before external effect in the durable profile; unknown external outcomes suspend/reconcile.
- A stale lease owner cannot write authoritative state after fencing epoch changes.
- Streaming event transport is not itself authoritative durable storage.
- Untrusted commands cannot share the developer host's unrestricted filesystem, network and credentials.

## 7. Definition of ready / done
**Ready:** upstream contracts stable; tests defined; threat model impact reviewed; owner assigned; performance budget specified if relevant. **Done:** code/tests/integration evidence; negative safety tests; version compatibility; docs and diagram updated; telemetry visible; gate reviewer acknowledges evidence. No time forecast is implied.

## 8. CI gate design
PR: static/type/schema/unit/offline mock/security lint. Merge: fuzz subset, SQLite tests and fixture integrations. Nightly: race/fault, provider capability, isolated sandbox tests. Release candidate: full adversarial/security/benchmark/upgrade and cross-domain acceptance. Any check that requires external API funding should have offline coverage and be opt-in in CI with recorded version/model metadata.

## Configuration and plugin integration acceptance
Implement a single source of truth for plugin/capability descriptors and one resolved effective-config object per run. Verify that disabling memory does not disable session history or the durable journal; skill loading does not grant tool access; switching an authorized memory provider does not introduce a second memory engine; resolved provider versions are pinned on durable resume; and configuration cannot disable kernel authorization. Regenerate affected diagram sources and image exports as part of documentation acceptance.
