# ADR 0008: Hierarchical Sub-Agents with Isolated Context Windows

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect  
**Scope:** Universal Base Agent Harness  
**Reference:** `langchain-ai/deepagents`, `HKUDS/OpenHarness`

---

## 1. Context and Problem Statement
When a single agent performs complex, multi-step tasks (e.g. searching 50 files for an obscure bug or analyzing voluminous server logs), intermediate tool results flood the single context window. After 15 turns, the agent suffers from context degradation ("Lost-in-the-Middle") and hits token limits.

## 2. Decision
We implement **Hierarchical Sub-Agent Delegation** (`SubagentCoordinator`):
1. A parent agent can invoke a specialized `subagent` tool, passing a scoped task objective and a restricted tool loadout.
2. The sub-agent spawns with its own **clean, independent context window**.
3. The sub-agent iterates autonomously across multiple turns to complete the sub-task.
4. When finished, only the child's final synthesized outcome is returned to the parent agent as a `ToolResult`.
5. All intermediate tool calls, raw file contents, and reasoning steps remain isolated in the child and do not pollute the parent's context window.

## 3. Consequences

### Positive:
* Dramatically extends the effective horizon of tasks the harness can complete.
* Keeps parent context lean, focused, and high-signal.
* Enables parallel delegation to multiple sub-agents.

### Negative / Trade-offs:
* Sub-agents run independent LLM loops, increasing total API calls.
