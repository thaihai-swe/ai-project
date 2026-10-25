# ADR-012 — Immutable Effective Configuration and Run Snapshots

**Decision: Accepted**

For every run, the runtime validates developer-supplied `HarnessConfig` and authorized overrides, resolves a complete immutable `EffectiveConfig`, and pins its canonical digest, sanitized provenance, and provider/capability identity manifest before model dispatch or external effects. Long-lived runs use the pinned snapshot for recovery; incompatible or unavailable adapters produce an explicit typed suspension/error, never silent substitution.

Agent Profile Registry, profile publication, inheritance, promotion and rollback are **outside the library scope**. Application developers own configuration change history outside this SDK. This decision replaces the former profile-related language in ADR-012 without changing run durability requirements.

**Verification:** equivalent config order gives identical digest; secrets are not serialized; unauthorized run overrides fail; configuration cannot weaken authorization; pinned recovery does not change with application configuration updates.
