# ADR 0017: Structured Clarification, Deliverable Presentation & Tool Result Pruning

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect  
**Scope:** Universal Base Agent Harness  
**References:** `@deepseek-ai/dsh-tool-ask-user`, `@deepseek-ai/dsh-tool-present`, `@deepseek-ai/dsh-tool-todo`, `@deepseek-ai/dsh-compaction-tool-result-pruner`

---

## 1. Context and Problem Statement
In interactive and autonomous agent sessions:
* **Ambiguity Handling**: When an agent hits an ambiguous branch or missing credential, it often either stalls, emits conversational filler, or makes dangerous unverified assumptions.
* **Deliverable Opacity**: Upstream UI callers (web apps, desktop tools) cannot easily discern which files were the primary deliverables of a turn versus incidental temporary test scripts.
* **Planning Blind Spots**: Complex multi-step tasks lack atomic progress tracking, leaving the user blind to which phase is executing.
* **History Transcript Bloat**: In 30-turn sessions, old tool outputs (`ls -la`, large `git diff`, test logs) consume 60% of the token window even after their relevance has expired.

## 2. Decision

### 1. Structured Clarification Gate (`ask_user_question`)
When confirmation or missing information is needed before proceeding:
* The agent invokes `ask_user_question` with structured question payloads:
  ```json
  {
    "questions": [
      {
        "id": "db_migration_mode",
        "header": "Database Migration Strategy",
        "question": "Which migration approach should we take for the tenant column?",
        "options": [
          {"label": "Zero-Downtime Expand/Contract (Recommended)", "description": "Adds nullable column first."},
          {"label": "Direct Table Lock", "description": "Immediate alteration with brief downtime."}
        ],
        "multi_select": false
      }
    ]
  }
  ```
* UI renders deterministic radio buttons or checkboxes; user choices are echoed back to the agent with stable IDs.

### 2. Deliverable Presentation Gate (`present`)
When modified or newly created files represent the user's requested deliverables:
* The agent must call `present(files: [{"path": "...", "description": "..."}])` before the final turn completion.
* UI immediately highlights these files, renders diff previews, and makes paths clickable.

### 3. Structured Todo Planning (`todo_write`)
For multi-step workflows:
* The agent records its plan via `todo_write(todos: [{"content": "...", "status": "pending"|"in_progress"|"completed"}])`.
* The tool enforces full replacement semantics, requiring at least one task to remain `in_progress` until completion.

### 4. Sliding-Window Tool Result Pruner (`compaction/pruner.py`)
* During context compaction (ADR 0006 & ADR 0016), tool outputs older than $K$ turns (default $K=4$) have their voluminous bodies replaced with a compact one-line cryptographic summary (`[Tool Result: bash exited 0; 4,210 bytes spooled to /tmp/agent_outputs/...]`).
* The model's deduction and subsequent commands are strictly preserved, retaining 100% of logical coherence while reclaiming up to 70% of historical token space.

## 3. Consequences
### Positive:
* Provides a deterministic, structured mechanism for human-in-the-loop decisions.
* Guarantees transparent UI deliverable presentation.
* Reclaims huge token headroom in long-horizon sessions via tool result pruning.
