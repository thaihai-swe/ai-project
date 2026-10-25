# Release and Compatibility Policy

**Document ID:** DOC-020  
**Version:** 0.1.0  
**Status:** Draft for review — not approved  
**Date:** 2026-10-25  
**Product:** Universal Agent Harness (`agent-harness`)  
**Master index:** `../DOCUMENTATION_MASTER_INDEX.md`

> **Scope note:** This is a proposed design specification, not an assertion that the described implementation already exists.

## 1. Package versioning

Version `agent-harness-core`, `agent-harness-extensions`, and `agent-harness-evals` independently with documented compatibility ranges. Before 1.0, breaking changes are permitted only with migration notes and test updates. Stable 1.x APIs follow semantic versioning and a deprecation window.

## 2. Supported surfaces

Public Python API exports, canonical event and checkpoint schemas, tool descriptor JSON schema, capability manifest version, documented adapter protocols and supported CLI/config syntax (if provided). Private implementation modules are not guaranteed stable.

## 3. Version matrix

| Surface | Compatibility strategy |
|---|---|
| Public Python imports | SemVer + consumer contract tests |
| Agent event envelope | `schema_version`; additive fields; unknown-type handling |
| Run checkpoints | versioned migration, strict validation and backup |
| Extension manifests | min/max supported core range |
| Adapter protocols | feature negotiation and conformance suite |
| Model provider behavior | capability matrix, not universal feature parity |

## 4. Deprecation

Mark deprecated APIs in docs and runtime warnings where safe, provide replacements and examples, specify earliest removal release, and avoid silently changing permission defaults. Security-critical patch exceptions require release notes.

## 5. Release channels

Alpha: core contract validation; beta: security/durability hardening; release candidate: integration and migration rehearsals; stable: signed artifacts, changelog, SBOM, test evidence, supported platforms and rollback instructions.

## 6. Data upgrade/rollback

Schema migrations are transactional where possible and keep versioned backups. Rollback that cannot safely convert newer checkpoints MUST refuse with an actionable error, never discard unknown fields or implicitly replay tools.

## 7. Release checklist

Tag/lock all package versions; run offline core tests; provider and adapter conformance; threat suite; crash recovery; cross-tenant tests; license/security scanning; docs link checks; sample projects; reproducible release metrics; approve release notes.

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
