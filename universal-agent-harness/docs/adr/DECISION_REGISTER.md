# Architecture Decision Register

This index covers the architecture decisions included in this documentation-only repository.

The design decisions below express intended behavior; they are not evidence of an implemented or tested SDK.

| ADR | Decision | State | Related specifications |
|---|---|---|---|
| [ADR-001](ADR-001-typed-cursor-gap-delivery.md) | Typed cursor-gap delivery | Accepted (design) | DOC-006, DOC-007 |
| [ADR-002](ADR-002-two-event-channels.md) | Two event channels | Accepted (design) | DOC-005, DOC-006, DOC-007, DOC-016 |
| [ADR-003](ADR-003-canonical-message-schema.md) | Canonical message schema | Accepted (design) | DOC-006, DOC-008, DOC-013 |
| [ADR-004](ADR-004-durable-dispatch-atomicity.md) | Durable dispatch atomicity | Accepted (design) | DOC-005, DOC-007, DOC-008, DOC-010 |
| [ADR-005](ADR-005-unknown-effects-never-blindly-retried.md) | Unknown effects never blindly retried | Accepted (design) | DOC-007, DOC-010, DOC-011 |
| [ADR-006](ADR-006-fail-closed-policy-enforcement.md) | Fail-closed policy enforcement | Accepted (design) | DOC-003, DOC-005, DOC-006, DOC-011 |
| [ADR-007](ADR-007-initial-durable-deployment-scope.md) | Initial durable deployment scope | Accepted (design) | DOC-007, DOC-012, DOC-013, DOC-016 |
| [ADR-008](ADR-008-evidence-provenance-and-untrusted-input.md) | Evidence provenance and untrusted input | Accepted (design) | DOC-008, DOC-011, DOC-013, DOC-017 |
| [ADR-010](ADR-010-explicit-plugin-capability-lifecycle.md) | Explicit plugin capability lifecycle | Accepted (design) | DOC-009, DOC-010, DOC-011, DOC-012, DOC-014 |
| [ADR-011](ADR-011-configuration-inheritance-and-enforcement.md) | Layered configuration and policy | Accepted (design) | DOC-006, DOC-009, DOC-011 |
| [ADR-012](ADR-012-immutable-effective-config-and-run-snapshots.md) | Immutable effective config and run snapshots | Accepted (design) | DOC-006, DOC-007, DOC-009 |
| [ADR-013](ADR-013-optional-bounded-harness-optimization.md) | Optional bounded harness optimization | Accepted (design) | DOC-015 |
| [ADR-014](ADR-014-remove-subagent-capability.md) | Subagent orchestration outside SDK scope | Accepted (design) | DOC-001, DOC-002, DOC-003 |

**Retired:** ADR-009 addressed release/schema version-management policy and is intentionally excluded from this repository. Its identifier is not reassigned.

**Decision boundaries:** ADR-014 excludes built-in subagent coordination. Technology-specific compatibility and recovery guards remain described in the owning design specifications, without a separate release/version policy.

For open architectural proposals, see [Architecture Decisions](ARCHITECTURE_DECISIONS.md).
