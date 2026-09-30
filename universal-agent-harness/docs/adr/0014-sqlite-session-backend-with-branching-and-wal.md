# ADR 0014: SQLite Session Backend with Branching, Forking & WAL Snapshots

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect  
**Scope:** Universal Base Agent Harness  
**References:** `@earendil-works/pi-session-backend-sqlite-node`, SQLite WAL Mode, Event Sourcing Pattern

---

## 1. Context and Problem Statement
Flat file JSONL session logging (ADR 0013) is excellent for linear streaming append and quick debugging. However, advanced autonomous workflows require sophisticated state management:
* **Session Branching**: Exploring alternative implementation strategies (e.g. attempting a major architecture refactor on branch `refactor-v2` while retaining the stable `main` session branch).
* **Session Forking**: Creating a new independent session seeded from an arbitrary turn of a previous session without duplicating gigabytes of history.
* **Concurrent Snapshot Isolation**: Reading point-in-time session state while a live agent worker is actively appending tool outputs, without blocking writes or risking SQLite database locks.

## 2. Decision
We implement a high-performance **`SqliteSessionBackend`** alongside the flat JSONL store:

```
~/.agent-harness/sessions/
├── {session_id}.sqlite         # Dedicated SQLite DB per session (WAL Mode)
├── {session_id}.sqlite-wal     # Write-Ahead Log for concurrent zero-lock reads
└── {session_id}.sqlite-shm     # Shared memory index
```

### Key Technical Capabilities:
1. **Tree-Structured Message Branching**:
   - Sessions maintain named branches (`main`, `branch-experiment-1`).
   - Every message points to its `parent_id`, forming an immutable Directed Acyclic Graph (DAG) of conversational turns.
2. **Zero-Lock WAL Snapshots**:
   - SQLite `PRAGMA journal_mode=WAL` and `PRAGMA synchronous=NORMAL` ensure that background analyzers, sub-agents, or UI inspectors can query session state concurrently without delaying active agent tool execution.
3. **Point-in-Time Forking**:
   - `session.fork(target_turn_id)` spawns a new session database whose root points directly to the historical turn snapshot, enabling zero-copy branch exploration.

## 3. Schema Specification
```sql
CREATE TABLE branches (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    head_turn_id TEXT,
    created_at REAL NOT NULL
);

CREATE TABLE turns (
    id TEXT PRIMARY KEY,
    branch_id TEXT NOT NULL,
    parent_turn_id TEXT,
    turn_index INTEGER NOT NULL,
    role TEXT NOT NULL,
    content TEXT,
    tool_calls JSON,
    tool_results JSON,
    token_usage JSON,
    created_at REAL NOT NULL,
    FOREIGN KEY(branch_id) REFERENCES branches(id)
);
```

## 4. Consequences
### Positive:
* Enables tree-based exploratory problem solving (branching and reverting dead-end refactoring attempts).
* Eliminates multi-process SQLite write-lock contention via WAL mode.
* Gives downstream applications (Coding Agent, RAG chat) the ability to offer "Undo Turn" and "Fork from Here" features.
