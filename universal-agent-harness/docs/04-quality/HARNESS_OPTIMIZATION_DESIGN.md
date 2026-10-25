# Harness Optimization Engine — Optional capability
**Status:** Adopted optional extension design; explicitly deferred beyond core MVP  
**Owner:** DOC-015; references DOC-009 and DOC-017  
**Requirement group:** OPT

## 1. Purpose and boundaries
An optional Harness²-inspired evaluation workflow improves versioned developer configurations through **Propose → Probe → Compare → Compose**. It is not a replacement for the Universal Agent Kernel, and the kernel must not depend on the optimizer. No remote benchmark executor or unrestricted network configuration is inherited from the research prototype.

## 2. Operational modes
- **off (default):** No optimization tasks execute.
- **evaluate_only:** Compare configurations and produce reports; never promote.
- **manual:** Suggest candidate profiles, require authorized promotion.
- **automatic:** Promote only inside an explicitly granted environment after all safety, regression, budget and policy gates pass; default remains manual or off.

Editable scope is an allowlisted subset of `system_prompt`, `tool_guidance`, `skills`, `memory_strategy`, `subagent_configuration`, `scripts` and `plugin_selection`. Scripts and plugins require isolated execution and unchanged capability-grant boundaries. The optimizer may never edit kernel code, platform permissions, sandbox isolation, tenant access, audit retention or active durable run snapshots.

## 3. Pipeline
1. Pin a baseline profile, task corpus, datasets, adapter versions, random seeds where possible and budget.
2. Generate candidates within user-authorized editable surfaces.
3. Validate schemas, dependency resolution, permissions and policy before probing.
4. Execute each candidate in isolated evaluation runs using the same kernel public APIs.
5. Capture outcomes, errors, tool traces, provider usage, citations, cost, latency and security events.
6. Compare against baseline, held-out tasks and regression tasks; report confidence and uncertainty.
7. Compose a new immutable candidate profile without mutating published versions.
8. Store versioned evidence and lessons, scoped by domain and data tenancy.
9. Promote only after applicable gates and rollback readiness; record actor, reason, tests and digest.

## 4. Experiment and lesson records
`ExperimentManifest`: hypothesis, allowed surfaces, budget, baseline snapshot, task manifest, eval version, isolation policy, scoring definitions.
`ExperimentResult`: baseline/candidate metrics, paired task identifiers, failures, confidence, trace references, comparator version.
`ImprovementLesson`: claim, evidence IDs, applicability domain, status (`proposed`, `validated`, `deprecated`), safety notes, tenant scope, expiration and provenance.

## 5. Required safeguards
- Held-out tests to reduce prompt/profile overfitting.
- Repeated stochastic runs when budget allows; no claims from one noisy outcome.
- Security regression suites as non-bypassable promotion gates.
- Resource caps and stopping rules for recursive optimization.
- No training/evaluation data leakage across tenants.
- Preserve negative results and experimentation costs.
- Dry-run fallback and rollback on degradation.

## 6. Acceptance criteria
| ID | Contract |
|---|---|
| OPT-001 | Optimization off means no optimizer execution, side effects or hidden model calls |
| OPT-002 | Unauthorized editable component is never mutated |
| OPT-003 | Candidate evaluation cannot bypass policy or sandbox |
| OPT-004 | Profile baseline and candidate are reproducibly referenced |
| OPT-005 | Failure/regression blocks automatic promotion |
| OPT-006 | All promotions are traceable and revertible |
| OPT-007 | Results distinguish task-quality gains from cost/latency tradeoffs |
| OPT-008 | Lessons are scoped, versioned and evidence-linked |
| OPT-009 | Active durable runs retain pinned configurations |
| OPT-010 | Experiment budget cap and stop behavior are enforced |

## 7. Roadmap position
Define profile snapshot contracts in P01, implement evaluation primitives incrementally from P01, and build this optional engine in P09 or later; recursive cross-task lesson reuse remains post-M5. No delay to M0/M1 solely for optimizer features.
