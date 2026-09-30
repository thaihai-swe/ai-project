# ADR 0004: Subprocess Sandboxing with Timeouts, Process Groups & Output Caps

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect, Infrastructure  
**Scope:** Universal Base Agent Harness  

---

## 1. Context and Problem Statement
Allowing an agent to execute arbitrary shell commands creates operational risks:
* Runaway processes (e.g. infinite loops, blocked network calls) hanging indefinitely.
* Zombie descendant child processes surviving after parent timeout.
* Memory exhaustion from massive stdout outputs (e.g. dumping a binary file or looping `find`).

## 2. Decision
We implement `SubprocessSandbox` with POSIX process group isolation:
1. Every command runs in an isolated process group via `os.setsid`.
2. Hard timeout enforcement (default 30,000ms). On timeout or cancellation, `os.killpg(SIGKILL)` is dispatched to the entire process group.
3. Output spooling: output is captured up to 30,000 characters. If output exceeds this threshold, full output is persisted to a temporary file and the tail snippet is returned with a notification path.
4. Clean environment: host environment is sanitized to prevent secret leakage.

## 3. Consequences

### Positive:
* Guarantees zero zombie processes on abort or timeout.
* Protects LLM context windows and system memory from output flooding.
* Protects host credentials.
