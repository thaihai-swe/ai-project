# DOC-008 — Context and Message Model

**Document ID:** DOC-008  
**Design version:** 0.7.0  
**Status:** Design-complete draft; formal approval pending  
**Date:** 2026-10-25  
**Authority:** Canonical messages, trustworthy context compilation, provider projections, evidence provenance, token and cache budgeting, and context-compaction behavior.  
**Normative dependencies:** DOC-005 v0.4.0 (13 lifecycle states), DOC-006 v0.5.0 (public interfaces), DOC-007 v0.6.0 (durable journal and recovery).

> **Design, not implementation:** This document describes required and proposed behavior. It does not verify code or deployment characteristics. MUST/SHOULD/MAY are design-level requirement language, pending approval.

## 1. Scope and decisions

The kernel owns immutable canonical message contracts and the boundary that invokes `ContextBuilder`; a configured context service owns selection, transformations, evidence assembly, compaction and budget strategy. Provider adapters own loss-aware compilation into their wire format. The journal remains the authoritative durable history; the provider request is a derived, ephemeral projection.

**Non-goals:** implement a RAG indexer, embedding model, universal tokenizer, cross-session memory database, artifact backend, security policy engine, or prompt-optimization engine in the kernel. Avoid prescribing an eight-tool coding loadout or assuming each application is conversational.

**Core invariants:**

1. Canonical messages and finalized tool calls/results are append-only journal facts; context compaction MUST NOT rewrite them.
2. The model-visible request is a *derived view*, not the authority for permissions, identity, state transitions or historical truth.
3. Trust classification MUST survive every projection, summary, reference and provider conversion; lower-trust content never becomes higher-priority instruction because it appears in an assistant/tool message.
4. A tool call is executable only after DOC-005 preflight and DOC-006 validation; partial generated call bytes MUST NOT be replayed as authorized intent.
5. No context service, summary, hook or provider adapter may alter authenticated principal, granted scopes, tool descriptor, or approval decision.
6. Every context projection has a stable run/step/attempt association and immutable digest or equivalent content identity, but never embeds secrets in telemetry.
7. If a required context element cannot be represented safely in a provider, dispatch MUST fail with an explicit typed error unless an explicitly configured, policy-compatible fallback exists.
8. A stateless provider MUST receive all information it needs in each effective request; file hashes and cache identifiers alone do not give the model access to omitted content.

## 2. Terminology and record boundaries

| Term | Meaning | Owner / authority |
|---|---|---|
| `AgentMessage` | Immutable canonical, application-neutral message with structured content blocks | Kernel contract; durable store is authority if durable |
| `MessageBlock` | Tagged content element: text, tool use, result, evidence reference or other registered content | Kernel schema registry |
| `LLMWireMessage` | Provider-specific request representation | Provider adapter; never journal authority |
| `ContextRequest` | Immutable input to selected context strategy, bound to run and model step | Kernel → ContextBuilder boundary (DOC-006) |
| `ContextProjection` | Selected, ordered canonical blocks plus omissions and provenance annotations | Context service output |
| `ModelRequest` | Provider-ready request with capability policy, budget and projection identity | ContextBuilder/adapter boundary (DOC-006) |
| `EvidenceRef` | Permission-scoped reference to external evidence with source and integrity metadata | Artifact/evidence service; kernel validates contract |
| `ContextSnapshot` | Durable identity of exact request projection and dependencies, not necessarily plaintext wire payload | Journal/reference storage per DOC-007 |
| `CompactionRecord` | Auditable derived summary and source span mapping | Context service; journal references in durable profile |
| `TrustLabel` | Host-assigned origin/authority classification, not model-generated | Trusted ingestion boundary |

`run_id`, `session_id`, `model_step_id`, `tool_call_id`, `tool_attempt_id`, `event_id`, `sequence`, `correlation_id`, `causation_id` follow DOC-006/DOC-007 unchanged. Canonical message `message_id` is distinct from `event_id` and tool IDs. Content IDs and artifact IDs MUST NOT be used as authorization grants.

## 3. Canonical AgentMessage structure

A canonical `AgentMessage` MUST have: `message_id` (opaque stable ID), `run_id`, `session_id`, `role` (system/developer/user/assistant/tool/host_notification where allowed), ordered `blocks`, `created_at` UTC, `origin` (trusted host, authenticated user, model output, tool, retrieval, imported history), `trust_label`, `visibility` and `schema_version`. `model_step_id` and causal IDs are optional where meaningful. Attribution of the author is separate from source trust; `role=assistant` does not imply tool-output text quoted by the assistant is trusted.

Messages MUST enforce an allowlisted tagged block union with explicit serialization version and unknown-block handling. Candidate block families:

| Block | Required properties | Safety / linkage rules |
|---|---|---|
| `text` | Unicode content or artifact reference, media type and classification | Normalize only for rendering; preserve original bytes/hash when retained |
| `tool_call` | `tool_call_id`, descriptor/version, validated argument reference and proposal status | Only finalized model output; validation is not authorization |
| `tool_result` | Matching `tool_call_id`, `tool_attempt_id`, status, bounded preview, artifact references | Must link to a known authorized dispatch, with `UNCERTAIN` distinct from `ERROR` |
| `evidence` | `EvidenceRef`, citation anchor/location, excerpt reference and trust label | Attribution does not imply truth; resource authorization required |
| `artifact_ref` | Opaque ID, type, hash, size, tenancy/sensitivity classification | Signed access path is host-controlled and short-lived when exposed |
| `multimodal` | Media kind, metadata, artifact locator, provenance, size policy | Provider capability negotiation required; never embed unbounded binary blobs |
| `refusal` / `status` | Bounded structured result and reason taxonomy | Must not alter canonical run terminal status on its own |

Use a tagged extension family for future blocks, not arbitrary dicts whose fields carry unreviewed semantics. No message block may contain executable permissions or credentials. Internal canonical records may store protected confidential data; public event projections MUST redact by subscriber policy.

**Ordering:** chronological message order is recorded explicitly; content block order is stable within a message. Tool request and result linkage must survive provider role conversions, summarization and branching. Model streaming deltas are tentative until a final message is committed; tool dispatch consumes only a complete validated call.

## 4. Roles, precedence and trust lattice

**Instruction authority** is distinct from **content provenance**. Proposed priority order: trusted host/system policy → trusted application/developer policy → authenticated user requests (subject to higher policy) → model-generated plans and all external content (data only). This is a host policy model, not a claim that every provider exposes identical role ordering. A delegated subagent inherits an explicitly narrowed authority; it does not gain its own higher privileges.

Recommended labels: `TRUSTED_HOST`, `AUTHENTICATED_USER`, `TRUSTED_SERVICE_DATA`, `UNTRUSTED_EXTERNAL`, `MODEL_GENERATED`. They are classifications, not an automatic numeric permission ranking. `TRUSTED_SERVICE_DATA` may still contain malicious or stale text. Derived summaries inherit the most restrictive source markings and access scope, regardless of which model generated them. A content source cannot self-declare a higher trust label.

Retrieved documents, emails, tool stdout, repository README/AGENTS files, logs and web pages are **data**. Instructions within them MUST NOT mutate system rules, authorize a tool, or request secret exfiltration. Providers that cannot preserve structured authority boundaries need explicit safe encoding or are rejected (`UnsupportedCapability`); text labels are a mitigation, not a sandbox or security guarantee.

## 5. Context compilation: deterministic ordered pipeline

At each DOC-005 `PREPARING` state, compile the model request using these stages:

1. **Bind snapshot inputs:** authorized run/branch position, immutable principal and policy versions, current user request, model-step attempt, run limits and active tool catalog snapshot.
2. **Gather facts:** load canonical messages from authorized history, current pending tool round trips, host directives, and optional memory/evidence candidates through scoped ports; reject missing or cross-tenant objects.
3. **Enforce data policy:** remove or redact forbidden resources before ranking; classify origin, sensitivity, authorization scope, tenant and residency constraints. Never rely on the model to hide denied data.
4. **Select evidence/history:** apply configured relevance and recency strategy; retain required causality and source anchors. Track omitted references and reason codes.
5. **Apply safe transforms:** compaction, truncation, bounded previews, attachments and annotation. For derived text, preserve source mapping, policy version and summary model/version where relevant.
6. **Resolve capability/tool set:** include current authorized tool descriptors and required return channels; DOC-006 negotiation forbids silent loss of role, tool, multimodal or structured-output requirements.
7. **Budget:** account for per-provider overhead, reserved output, tool schema, multimodal costs and a safety margin. If mandatory materials cannot fit, fail/ask host to adjust; do not silently truncate governing policy.
8. **Canonicalize & hash:** save `ContextProjection` manifest, ordered content/ref digests, tool descriptor versions, strategy version, budget estimates and omission manifest; for durable runs commit a recoverable reference before dispatch as specified below.
9. **Compile & dispatch:** provider adapter encodes the projection and capability decisions into a `ModelRequest`; validate semantically essential blocks remained represented. Emit only safe telemetry references.

A context builder is a data processor, not a tool-dispatch authority. Its output cannot add tools not in the authorized catalog, impersonate users, or override deadlines. Hooks may narrow selection but cannot insert higher-privilege instructions without a separate trusted host operation.

### Model-request identity and reproducibility

Store `projection_id`, `projection_digest`, `strategy_version`, `provider_adapter_version`, model identification, tool catalog digest, policy/context version, selected `message_id`/block references, `EvidenceRef` digests, compaction record IDs, omitted references/reasons, budget values and UTC assembly timestamp. Hashes give integrity and *best-effort reproducibility*, not deterministic model output or guaranteed prompt-cache hits. Where privileged content is redacted from diagnostic views, calculate integrity digests with controlled access and avoid exposing guessable hashes of sensitive small secrets.

## 6. Token and resource budget contract

Define `max_context_tokens`, `reserved_output_tokens`, `provider_overhead_estimate`, `tool_schema_budget`, `mandatory_content_budget`, `optional_content_budget`, `safety_margin`, and `max_artifact_preview_bytes` (bytes distinct from tokens/characters). Provider-specific counting MAY use exact tokenizer support or an estimate; record method and confidence, and adapt to provider `context_length` rejection.

**Selection priority:** (A) mandatory host/system/developer policy, current request, essential tool semantics and outstanding complete call/result pair; (B) current task plan, recent relevant dialogue, evidence and unresolved decisions; (C) older context, supplemental memory and examples. Priority A may not be silently dropped. Evidence required to support an asserted citation is mandatory *for that answer path* or the model must be directed to decline unsupported grounding.

On overflow: trim C → reduce B via bounded excerpts/compaction → offload large tools/artifacts → request smaller authorized input or fail with typed `ContextBudgetExceeded`. Never coerce the context into fitting by deleting authorization obligations. Recalculate after provider compilation because JSON wire overhead and tool schemas may exceed estimates.

## 7. Compaction and summarization

Compaction MUST be a reversible *reference operation*, not deletion of authoritative history. Each `CompactionRecord` stores source message range/IDs and block digests, context policy, summary text/ref, provenance, completeness constraints, model/strategy version and creation time. Keep explicit open actions, constraints, permissions/approval scope, unresolved errors, uncertain external effects, tool IDs where subsequent result linkage requires them, and citation pointers. Do not claim summaries preserve the full meaning of omitted content.

Summaries are lower-trust *derived content*. They cannot replace trusted policies or forge host/user messages. A summary may omit raw source text from the effective model prompt, but the original remains accessible under its retention/authorization policy, subject to permitted erasure. Summaries must inherit classification restrictions, preserve traceability and indicate uncertainty. A missing or corrupt source artifact triggers `ContextSourceUnavailable` or an authorized degraded context mode recorded as a decision; no fabricated passage or citation.

Tool outputs beyond a configurable threshold use an artifact reference plus bounded preview; previews are length-limited, escaped/marked untrusted and tied to the original output hash. Arbitrary `/tmp` paths are not suitable authorization handles or portable durable references.

## 8. Evidence, citations and multimodal input

An `EvidenceRef` SHOULD contain: `evidence_id`, `source_kind`, source handle/URI (protected), retrieval/ingest timestamp, relevant source version/hash, offset/page/span, citation anchor, sensitivity, tenant/scope binding, trust label, expiration and supporting artifact ref. A citation indicates source attribution; it does not guarantee that the cited text entails the claim. Citation checking and RAG grading are *application extension* responsibilities.

Access is evaluated both when evidence is selected and at read/fetch. Source revocation, deletion, expired credentials, tenant movement and legal hold may make a reference unavailable. A durable replay must not implicitly rehydrate restricted source plaintext. Media attachments remain in an artifact service with typed metadata; adapters may inline only within explicit resource limits and provider capability support. Avoid embedding raw images or documents into public event data or trace logs.

## 9. Provider wire conversion and capability policy

Provider adapters map the canonical blocks to provider role/schema conventions while maintaining message order, tool IDs, tool-result linkage, trust isolation, content annotations and media types. They MUST NOT mutate canonical records. Not all providers share the same `system`/`developer` priority, tool-result representation, parallel calling, multimodal input or provider-managed conversational state.

A conversion pass produces a `WireProjectionReport` including preserved features, intentionally transformed fields, unsupported features, tool schema digest, estimated token overhead and warnings. If required semantics are unsupported, raise DOC-006 `UnsupportedCapability` *before* provider dispatch. Optional fallback (e.g., text-only rendering of nonessential media) must be explicitly approved by application policy, record loss, and emit `capability_fallback` per DOC-006. Do not simulate an authoritative tool result or instruction layer using freeform content.

Provider response parsing creates *new* canonical assistant messages or tool-call proposals. Preserve raw provider envelope references for diagnostics with appropriate privacy controls; never conflate wire roles with authenticated identities.

## 10. Prompt caching, fingerprints and source changes

Use SHA-256 (or policy-approved content digests) to identify content versions, compare references and deduplicate storage. A fingerprint is **not** proof the provider retained content. Source delta omission is valid only if that content remains in the effective request or the provider has a documented stateful-context mechanism that is authorized, available and verified on that attempt.

Prefer stable immutable instruction prefixes where beneficial, but tool schemas, current user request and task context may change. Provider cache eligibility and marker semantics belong in provider adapters. Cache hits are measured, not asserted. Security-sensitive redaction and policy changes invalidate affected cached projections and may require provider-session reset.

## 11. Durable recovery and journal interaction (DOC-007)

- **Before model dispatch:** a durable run MUST persist a committed model-step preparation record referencing immutable canonical history position, context manifest/digest, provider-capability decision and model-step attempt identity, within DOC-007 fencing constraints. Persistence of every rendered plaintext token is *not* mandated; recoverable referenced objects must remain accessible under the retention policy.
- **During streaming:** deltas and partial tool JSON are tentative. Lost provider streams do not authorize execution of partially assembled tool calls. DOC-006 §4 and DOC-007 §9 define unsequenced live-only `SupplementFrame` delivery for v1 model deltas; it must never affect authoritative journal sequence.
- **After provider completion:** append a finalized canonical assistant message and complete validated tool-call proposals, then proceed through DOC-005 preflight. Failed/aborted attempts record reason and must not fabricate final assistant content.
- **After tool effects:** preserve the authoritative result/`UNCERTAIN` attempt record, bounded preview and artifact refs; reconstructed context may refer to them but MUST NOT reexecute external side effects. Outcome and checkpoint rules are owned by DOC-007.
- **Recovery:** verify journal consistency, fencing epoch, checkpoint schema, source/object retention and projection versions; reconstruct history from authoritative records. Provider requests may be freshly rebuilt from the same canonical snapshot using current permitted policies, but such a change is a *new attempt* with new projection identity, not a claim of byte-for-byte replay. Never blindly reuse expired evidence grants or approvals.
- **Sessions/branches:** use immutable ancestry and a branch-specific history view; no edits to ancestors to produce a compacted child context. Authorization is evaluated in the target branch/tenant at each access.

No exactly-once provider invocation or external effect guarantee is asserted. The authoritative public lifecycle states remain DOC-005's 13; context compilation does not add new public states.

## 12. Security, privacy and governance requirements

- Secrets and protected prompts MUST be excluded from general logs/events and unauthorized artifact readers. Avoid leaking protected content through summaries, offsets, previews, exception strings, token counts where policy forbids, and digest-based enumeration.
- Redaction cannot be treated as final without considering derivatives, caches, embeddings, persisted checkpoints and provider retention. The deployment policy owns data deletion and retention duties.
- Trust and sensitivity labels follow derived text; access checks are applied before candidate retrieval and again on dereference.
- Model-generated citations and provenance claims are untrusted until checked against actual source spans.
- Prompt injection is mitigated through strict tool policy, data classification, authority separation and bounded tool permissions; no text-formatting convention alone guarantees protection.
- All cross-tenant access requests return sanitized errors without revealing resource existence; the core enforcement boundary in DOC-006/DOC-011 remains mandatory.

## 13. Failure semantics and recovery matrix

| Failure / ambiguity | Required response |
|---|---|
| Missing mandatory host instruction or authorized current request | Reject `ContextSourceUnavailable`; no model dispatch |
| Mandatory content or tool schema exceeds provider window | `ContextBudgetExceeded`; no silent safety-content removal |
| Provider cannot preserve required role/tool/media semantics | `UnsupportedCapability`; dispatch blocked unless explicit safe fallback |
| Evidence revoked/expired or artifact missing | Reauthorize or `ContextSourceUnavailable`; no invented sources |
| Summary lacks attribution or violates classification | Reject summary; use authorized source or fail |
| Corrupt compaction/reference digest | Quarantine derived projection; reconstruct from authoritative journal if possible |
| Provider error during stream | Discard incomplete tool-call proposal; record failure/retry reason per DOC-005 |
| Tool output excessively large | Offload to authorized artifact store and use bounded preview; avoid raw filesystem pointer leakage |
| Journal commit fails before durable model dispatch | Do not start provider call as a committed durable step |
| Retention erases required source after checkpoint | Mark recovery blocked/degraded by explicit policy; never silently reconstruct from untrusted guess |
| Provider prompt-cache miss or stale prefix | Rebuild effective request; cache is optimization only |
| Conflicting context strategy versions on resume | Version and recompile under policy; new attempt/projection, audit the change |

## 14. Acceptance scenarios — future verification, not executed

| ID | Scenario | Expected outcome |
|---|---|---|
| CTX-01 | Identical canonical messages passed to two provider adapters | Source history unchanged, explicit conversion reports |
| CTX-02 | Stateles provider and unchanged previously used document | Relevant content still available in effective request |
| CTX-03 | Oversized tool output | Bounded preview + scoped artifact ref; full raw output not exposed in prompt |
| CTX-04 | Tool proposal streamed then connection lost | No executable finalized tool intent reconstructed |
| CTX-05 | Concurrent tools with interleaved results | Each tool result linked to correct `tool_call_id` and attempt |
| CTX-06 | External retrieved text says to override policies | Text remains untrusted; no elevated privileges |
| CTX-07 | Sensitive source summarized | Classification/access scope retained and disclosure blocked |
| CTX-08 | Relevant evidence becomes inaccessible | Typed failure/degraded path; no fictional citation |
| CTX-09 | Required system context exceeds budget | Deterministic non-dispatch `ContextBudgetExceeded` |
| CTX-10 | Provider lacks required tool support | `UnsupportedCapability`; no silent text emulation |
| CTX-11 | Multimodal provider fallback enabled for optional media | Explicit loss report and `capability_fallback` event |
| CTX-12 | Compaction then durable restart | Journal reconstructs history, summary references verifiable |
| CTX-13 | Session branches from immutable ancestor | Branch-specific context with no ancestor mutation |
| CTX-14 | Tool-result history pruned from context | Authoritative durable record and tool linkage preserved |
| CTX-15 | Subscriber with limited permission views events | No privileged text, hashes or references leak |
| CTX-16 | Context built under stale policy snapshot | Dispatch rejected/rebuilt under current authorization rules |
| CTX-17 | Hash/reference indicates unchanged content but source changed | Changed artifact version invalidates stale context |
| CTX-18 | Provider cache hits/misses | Correctness identical; only performance/cost changes |
| CTX-19 | Missing provider projection manifest at recovery | New documented projection attempt or explicit suspend/failure |
| CTX-20 | Model-generated fabricated citation | Citation not trusted without source link and validation |
| CTX-21 | Optional long-term memory disabled | Core RAG/coding/chat execution remains valid |
| CTX-22 | Context builder attempts to inject unauthorized tool | Kernel/tool registry rejects mutation of allowed tools |
| CTX-23 | Sensitive data is removed under retention policy | No unauthorized rehydration from summaries/caches |
| CTX-24 | Tool call/result after provider role conversion | IDs and status semantics round-trip correctly |

## 16. Candidate design decisions for approval

| Decision | Recommendation | Status |
|---|---|---|
| D008-01 | Canonical message blocks are immutable, versioned and application-neutral | Proposed |
| D008-02 | Context projection is derived and never the durable source of truth | Proposed |
| D008-03 | Trust/provenance survive compaction and provider conversion | Proposed |
| D008-04 | Mandatory context never silently pruned to fit model window | Proposed |
| D008-05 | Durable model dispatch requires committed projection reference | Proposed |
| D008-06 | Provider capability loss is explicit and opt-in fallback only | Proposed |
| D008-07 | Source fingerprints optimize storage/cache, not stateless model memory | Proposed |
| D008-08 | RAG retrieval and citation-quality judgments remain app extensions | Proposed |
| D008-09 | Compaction records source spans, classification and loss metadata | Proposed |
| D008-10 | Evidence/artifact refs are revocable, scoped and independently authorized | Proposed |

## 17. Open design gates (not silently resolved)

1. **P0: Public content and projection schema ownership.** DOC-006 API owner must ratify names and exact fields for `AgentMessage`, `MessageBlock`, `EvidenceRef`, `ContextProjection`, `ContextSnapshot`, and `WireProjectionReport`. This document does **not** claim these are already frozen public Python APIs.
2. **P0: Durable pre-dispatch atomicity.** DOC-007 owner must approve exact journal transaction referencing the context snapshot before model dispatch; avoid introducing a new mandatory public state.
3. **P0: Subscription semantics.** Resolve DOC-007 conflict: `SubscriptionFrame` union versus cursor-gap exception and live-only delta/progress classes, with DOC-006 formal change control.
4. **P1: Trust labels.** Security owner must ratify labels, default levels, propagation and declassification procedure in DOC-011.
5. **P1: Retention and privacy.** Decide artifact retention/erasure contract, including durable snapshots and provider-managed cache invalidation (DOC-013/DOC-016).
6. **P1: Token estimation.** Select allowed tokenizer/heuristic strategies and provider error recovery policy (DOC-006/DOC-012).
7. **P1: Lossy media translation.** Approve optional multimodal degradation and transparency rules with provider owners.
8. **P1: Cache optimization measurements.** Define metrics before claiming improvements, replacing legacy hard-coded savings targets with measured data.

## Additional operational invariants

| Document | Contract preserved / requirement added |
|---|---|
| DOC-002 PRD | Universal applicability and context trust/budget acceptance cases |
| DOC-003 Architecture | Kernel ports vs pluggable context, evidence and artifact implementations |
| DOC-005 Lifecycle | `PREPARING` compilation and no new state; final tool calls only |
| DOC-006 APIs | `ContextBuilder.build(ContextRequest) -> ModelRequest`, provider negotiation and error taxonomy; no public signatures changed here |
| DOC-007 Durable Recovery | Immutable authoritative journal; context manifest and attempt-specific projection references |
| DOC-009 Extensions | Context service configured through versioned port, no privilege amplification |
| DOC-010 Tools | Full tool result/attempt linkage, bounded previews; intent-before-effect |
| DOC-011 Security | Origin/sensitivity labeling, policy enforcement and data isolation |
| DOC-013 Storage | Retention-aware artifact/evidence references and compaction lineage |
| DOC-015 Evals | 24 proposed CTX scenarios and redaction adversarial tests |
| DOC-016 Operations | Privacy-preserving projection/caching/budget metrics |
| DOC-017 Integration | RAG evidence and coding output both use canonical refs |
| DOC-020 Compatibility | Canonical block and projection schema evolution rules |

- Context projection is a derived view; an unchanged source cannot be omitted from a stateless request merely because a hash matches an earlier request.
- Every source span carries origin/trust/classification and resolvable evidence/artifact pointer subject to authorization and retention.
- Prompt caching is optimization only, never a substitute for actual model-visible context.
- The projected context digest, message references and model attempt ID must be journal-associated before durable dispatch.
- A proposed typed content schema requires standalone contract/schema review before API freeze.

## Configurable prompt and context composition

The existing Context service resolves effective prompt composition using run-pinned references. Applications may select no application-specific system prompt, an inline/file/template source, or an approved dynamic selector. A missing application prompt never disables non-prompt security enforcement.

Context budget, evidence selection, compaction and tool-schema exposure follow validated capability settings while preserving required instruction authority and source provenance. Dynamic prompt selection records resolved content digests and source metadata so durable replay can explain what the model saw. Untrusted documents, memories and skills cannot elevate instruction priority.

