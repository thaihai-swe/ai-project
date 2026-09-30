# ADR 0007: Four-Stage Granular Lifecycle Hooks

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect  
**Scope:** Universal Base Agent Harness  
**Reference:** `@earendil-works/pi-agent-core`

---

## 1. Context and Problem Statement
Monolithic agent frameworks often provide either zero interception points or rigid callback systems that cannot influence the execution loop (e.g., stopping a run, altering prompt context, or mutating tool results).

To enable domain adaptations (such as RAG chunk annotation injection, security rate limits, and custom continuation decisions), the harness requires well-defined, lifecycle interception points.

## 2. Decision
We adopt the four-stage lifecycle hook model from `@earendil-works/pi-agent-core`:
1. **`prepare_request`**: Runs immediately before every LLM request. Rebuilds and formats canonical context, injecting external knowledge or system directives.
2. **`before_tool_call`**: Preflight barrier executing after tool arguments are validated. Can inspect parameters, block execution, or attach `terminate: true` to prevent follow-up calls.
3. **`after_tool_call`**: Executes after tool completion and output offloading, but before final tool events are emitted. Can mutate outputs or audit telemetry.
4. **`finish_turn`**: Finalizes a completed turn before `turn_end`. Can return `{ action: "continue" }` (forcing another request) or `{ action: "end" }` (halting immediately).

## 3. Consequences

### Positive:
* Provides full programmatic control over the loop without modifying core engine code.
* Downstream applications (Enterprise RAG, Coding Agent) cleanly plug into hooks for domain logic.
* Guarantees message processing barriers before tool execution begins.
