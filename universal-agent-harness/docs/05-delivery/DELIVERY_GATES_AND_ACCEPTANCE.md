# Delivery Gates and Release Evidence — Companion to DOC-018/019
**Status:** Planned acceptance criteria; no tests executed

## Gate dossier template
For every G00–G11 create a gate dossier with phase, owner, design references, feature flags/config profile, completed tickets, positive and negative test output, failure findings, security exceptions, known gaps, rollback action, reviewer and decision timestamp. A missing dossier means the gate is not met.

## Entry/exit requirements
G00 design: all public contracts and accepted ADRs reconciled. G01 schema: stable serialization and capability negotiation. G02 runtime: legal and illegal lifecycle transition tests, token and cancellation streaming. G03 security: complete deny/approve paths. G04 context: provenance and budget tests. G05 durability: crash matrix and uncertainty. G06 plugin: lifecycle and scope safety. G07 infrastructure: isolation and protocol compatibility. G08 operations: traced incidents and delegation limits. G09 evals: reproducible comparative evidence. G10 downstream: three different app archetypes on unchanged core. G11 release: migration, rollback and release governance.

## Metric definitions (targets to calibrate)
Measure correctness/task completion against fixed datasets; permission bypass count must be zero in specified adversarial suites; uncertain external effects must be identified (never silently marked successful); recovery point and resume latency measured under fault injection; p50/p95 model time, harness overhead and first-token latency separately; prompt/cache hit as observed, not assumed; cost per scenario with retry/tool lookup included; test flakiness rates disclosed. Absolute latency/token/cost targets require a calibrated workload; do not reuse unverified legacy marketing numbers.

## Stop-ship conditions
Permission bypass; false positive 'successful' external side effect; inconsistent committed journal; stale writer commits; message/projection loss of mandatory instructions; tenant data leakage; unisolated untrusted code; unresolved incompatible public API break; absent rollback/migration plan for a stateful release.
