# Observability and Operations

**Document ID:** DOC-016  
**Version:** 0.1.0  
**Status:** Draft for review — not approved  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Telemetry data model

Every event/tracing span carries run/session IDs, parent-child relation, step index, tool call ID, provider model, correlation ID, trace sampling hint and redaction classification. Emit a consistent state summary at completion, cancellation, failure or suspension.

## 2. Operational metrics

Track concurrent runs, active approvals, suspended age, context utilization, request retries, tool start/end, sandbox cleanup, event journal lag, resume attempts, idempotency reconciliation, cached tokens and cost estimates. Disaggregate by application profile and provider; tenant labels are security-controlled.

## 3. Structured logging

Use JSON logs with stable event types and sanitized arguments. Do not publish full prompts, raw secrets, user documents or bearer credentials by default. Sensitive audit records have separate access controls, retention and deletion policy.

## 4. Alerts and SLOs

Propose alerting for orphaned executions, stuck approvals, high uncertain-effect count, backlog, unexplained provider failures, policy-denial spikes and tenant boundary violations. Establish numerical SLOs only after baseline measurements and operational ownership.

## 5. On-call operations

Runbook: locate run by ID; inspect last consistent checkpoint; check last tool intent/outcome; detect pending approval/side-effect ambiguity; reconcile external action if possible; resume only with authorization; capture immutable incident trace. Never replay an uncertain external write simply to repair a UI state.

## 6. Deployment

Document environment configuration, secret rotation, database migration/drain ordering, rolling upgrades, backup restore and audit retention. Expose health endpoints from an application host rather than building an HTTP server into kernel.

## 7. Failure drills

Disconnect provider mid-stream; crash between tool dispatch and acknowledgement; kill sandbox host; deny policy after previously approved request; make journal storage unavailable; restore backup; verify event ordering, status and no unapproved retries.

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
