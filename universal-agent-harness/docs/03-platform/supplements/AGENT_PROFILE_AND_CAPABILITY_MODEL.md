# Agent Profile and Capability Model
**Status:** Adopted design direction; pending verification  
**Owners:** DOC-006, DOC-009, DOC-017, DOC-020  
**Requirement group:** PROF/CAP

## 1. Purpose
Reusable immutable agent profiles specify desired behavior independently of a particular application runtime. A capability registry discovers pluggable implementations, validates settings, and resolves what can be activated. No application may change kernel internals to install a capability.

## 2. Profile identity and lifecycle
Canonical keys: `profile_id`, `version` (SemVer-style), `schema_version`, `parent_ref`, immutable content digest, provenance, capability manifest, policy constraints, model settings and prompt references.

Lifecycle: **DRAFT → VALIDATED → PUBLISHED → ACTIVE → DEPRECATED → RETIRED**. `ACTIVE` denotes the version selected for newly started runs. Previously started runs continue with their pinned snapshots. Rollback changes the active selection; it does not rewrite historical run journals. Copy and clone create new versions/IDs, not mutations of published artifacts.

## 3. Capability registry
Every capability must declare:
- Stable fully qualified ID, human description and semantic version.
- Strict settings schema and schema migration metadata.
- Runtime service interfaces and optional adapter requirements.
- Dependency constraints and mutually exclusive capabilities.
- Requested permission scopes and effects (read, write, network, external-side-effect).
- Activation mode: eager, on-demand, scoped-to-subagent, or disabled.
- Resource budgets and secret reference requirements.
- Health checks and lifecycle hooks; cleanup on partial activation failure.

Tools, skills, MCP connections, memory providers and prompts can be capabilities, but configuration management must not invent a second orchestration loop.

## 4. Activation flow
Discover → validate descriptors → resolve dependencies → check compatibility → authorize grants → provision adapters → health-check → activate → expose tools/context → monitor → deactivate and release. On failure, roll back newly acquired resources and report a typed activation error. Lazy activation must perform the same enforcement checks at first use.

## 5. Prompt management
Support `disabled`, `default`, `inline`, `file`, `template` and `dynamic selector` modes, each with explicit version/source identity and strict template-variable validation. Disabling an optional application system prompt does not disable mandatory kernel invariants. Dynamically selected prompts are resolved and recorded before model dispatch for reproducibility. Prompt content is treated according to its trust label; untrusted content never becomes system authority.

## 6. Versioning and compatibility
Maintain separate version axes for SDK, plugin interface, profile schema, event schema, message schema and journal schema. Compatibility must be tested rather than inferred only from version syntax. Hot-swapping an adapter is permitted only between runs unless a documented quiescent migration protocol is implemented.

## 7. Requirements and acceptance
| ID | Requirement | Verification |
|---|---|---|
| PROF-001 | Immutable published profile versions | Mutation rejected and hash stable |
| PROF-002 | Clone and rollback | Historical run unchanged after rollback |
| PROF-003 | Profile inheritance validation | Cycle and missing-parent tests |
| PROF-004 | Profile compatibility checks | Unsupported provider/tool combination fails clearly |
| PROF-005 | Scoped run overrides | Unauthorized override rejected |
| CAP-001 | Deterministic dependency resolution | Order-independent output |
| CAP-002 | Explicit capability grants | Unauthorized feature never mounts |
| CAP-003 | Partial activation cleanup | No leaked resources after failure |
| CAP-004 | Version mismatch handling | Typed error, no silent activation |
| CAP-005 | Lazy activation safety | Authorization checked at use time |
| CAP-006 | Safe deactivation | Resources released and tool catalog updated |
| PRM-001 | Prompt source configuration | All supported source modes test |
| PRM-002 | Template validation | Missing/unknown variables fail explicitly |
| PRM-003 | Prompt provenance | Prompt source and version recorded in run snapshot |

## Provider selection and configuration contracts
Published profile revisions request stable capability IDs and optional compatible provider versions. Selection must be resolved from registered provider descriptors, with schema-validated settings, dependency checks and policy intersections. Profile activation does not create a second skills manager, memory service or tool engine. Existing runs retain provider and profile pins even if the default profile changes.
