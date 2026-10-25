# Review Order and Open Decisions

Review DOC-001 through DOC-020 in numeric order, approving one document at a time. Every document is currently a draft; never treat this archive as an approved code specification by default.

## Key decisions for early approval

1. Third-party dependency policy: first-principles orchestration vs blanket library bans.
2. Public `AgentRuntime`/`ModelProvider`/`ToolContext` API signatures.
3. Authoritative journal backend, leases and checkpoint behavior.
4. Capability authorization and approval expiry semantics.
5. Trusted process execution vs isolated sandbox provider.
6. Supported MCP transports and provider feature capability matrix.
7. Source compatibility with already implemented FEAT-01–FEAT-12.
8. Reconcile original nineteen ADRs when source files become available.

## Source material

- `legacy/UNIVERSAL_AGENT_HARNESS_PRD.md` (original PRD v1.2.0)
- `legacy/SYSTEM_ARCHITECTURE.md` (original architecture v1.0.0)
- `legacy/SYSTEM_DESIGN.md` (original behavior specification v1.0.0)

## Documentation sequence

Foundation DOC-001–004 → Kernel DOC-005–008 → Platform DOC-009–014 → Quality DOC-015–017 → Delivery DOC-018–020.
