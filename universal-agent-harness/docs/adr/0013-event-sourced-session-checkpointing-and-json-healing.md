# ADR 0013: Event-Sourced Session Checkpointing & Deterministic JSON Healing

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect  
**Scope:** Universal Base Agent Harness  
**References:** Event Sourcing Pattern, `json_repair` Library

---

## 1. Context and Problem Statement

### Problem A: Session Fragility & Disaster Recovery
Long-running agent workflows (e.g. refactoring 40 files, running a complete regression test suite) take 10–25 minutes. If a machine reboots, a browser tab closes, or a transient network error occurs, standard in-memory agent transcripts are completely lost, forcing the user to restart the entire workflow from scratch.

### Problem B: Minor JSON Syntax Malformations
Under complex multi-step reasoning, even frontier foundational models (GPT-4o, Claude 3.5 Sonnet) occasionally emit minor JSON formatting errors in tool calls:
* Markdown fences: ` ```json {"file_path": "main.py"} ``` `
* Trailing commas: `{"command": "pytest", "timeout": 30,}`
* Unquoted property names: `{file_path: "app.py"}`
* Unescaped newlines inside strings.

Standard `json.loads()` crashes on these minor issues, triggering unnecessary retry rounds and burning tokens.

## 2. Decision

### Decision 1: Event-Sourced Session Checkpointing (`SessionStore`)
1. Every emitted event (`agent_start`, `turn_start`, `message_end`, `tool_end`, `turn_end`) is appended synchronously to an immutable JSONL file:
   `~/.agent-harness/sessions/<session_id>.jsonl`.
2. The agent provides `Agent.resume(session_id)`:
   - Reads the JSONL event log from disk.
   - Replays events through the state machine, reconstructing the exact `AgentMessage` transcript and active Tier-2 tool loadout.
   - Continues execution seamlessly from the last completed turn.

### Decision 2: Deterministic JSON Healing Pre-Processor (`repair_json`)
Before raw tool argument strings are passed to `Pydantic.model_validate()`:
1. They pass through a zero-dependency in-process `repair_json(raw_str)` parser.
2. The parser automatically:
   - Strips leading and trailing markdown code blocks (` ```json ` ... ` ``` `).
   - Removes trailing commas before closing braces/brackets (`,\s*}` $\to$ `}`).
   - Quotes unquoted alphanumeric keys (`([{\s,])([a-zA-Z0-9_]+):` $\to$ `$1"$2":`).
   - Balances missing closing brackets/braces if generation was cut off.
3. If repair succeeds, execution proceeds with zero token waste and zero retry loops.

## 3. Consequences

### Positive:
* Workflows are completely resilient to client disconnects, process restarts, and crashes.
* Full historical execution replayability for compliance audits and debugging.
* Eliminates ~99% of syntax-driven tool call validation errors.

### Negative / Trade-offs:
* Adds a sub-millisecond JSON parsing pre-pass on tool calls.
* Requires disk storage for session JSONL event logs (automatically purged after configurable retention period).
