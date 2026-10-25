# DOC-020 — Release and Compatibility Policy
**Version:** v0.8.0 design | **Status:** Proposed

## Version boundaries
- Python distribution versions, public SDK contract versions, event envelope schema versions and persisted journal format versions must be separately identified.
- Public APIs, canonical lifecycle semantics, trust metadata, tool descriptor fields, and journal replay behavior are compatibility surfaces.
- Internal adapters and experimental capabilities must be explicitly marked as non-stable.

## Compatibility rules
| Change | Classification | Required action |
|---|---|---|
| Optional additive field with default | Potentially minor | Forward/backward reader tests |
| Removing/renaming public field or event | Breaking | Major version, migration guide |
| Changing event ordering or state semantics | Breaking | Major version and replay migration test |
| Adding provider capability flag | Potentially minor | Explicit negotiation and fallback tests |
| Changing security default | Security-sensitive | Independent approval; never silently weaken policy |
| Journal schema mutation | Migration | Versioned, transactional, tested rollback/restore plan |

## Event and journal compatibility
Consumers must tolerate documented additive metadata; must reject unknown mandatory major event versions. Event sequence is scoped to a run. A cursor gap requires documented snapshot/restart behavior, not fabricated historical events. Persistent journal migrations require backup, schema marker and crash safety validation.

## Release process
1. Confirm documented decisions and change classification.
2. Run deterministic tests, adverse-path evaluations, threat checks, and compatibility fixtures.
3. Generate signed or checksummed release manifest and human-readable changelog.
4. Deploy through staged cohorts with rollback trigger metrics.
5. Retain migration and incident rollback instructions.

## Design release versus software release
Version v0.8.0 is a **design candidate**, not an API stability guarantee or a shipped SDK. Formal stability starts only after separate approval and tested implementation.

## Cross-document and verification rules
- Normative lifecycle: DOC-005; public API: DOC-006; authoritative journal: DOC-007; messages and context: DOC-008.
- Kernel authorization occurs before any external tool invocation; reauthorization occurs after resume or security-context changes (DOC-011).
- Persistence of an intent does not prove its external side effect succeeded. Unknown results are reconciled or suspended, never blindly retried.
- All acceptance criteria in this library are **design specifications**, not evidence of passing implementation tests.

## SDK and configuration compatibility

Version `HarnessConfig` and `EffectiveConfig` schemas,, capability descriptors, provider/adapter contracts, message/event schemas and journal formats independently. Public configuration digest changes never silently migrate active durable runs. Activation requires capability compatibility checks; on restart, unavailable pinned providers or policy revocation cause explicit suspension. Migrations require test fixtures for old/new schemas, secure redaction, rollback and refusal of incompatible changes. Adopting an evaluated configuration creates a new configuration digest, not an in-place mutation.

