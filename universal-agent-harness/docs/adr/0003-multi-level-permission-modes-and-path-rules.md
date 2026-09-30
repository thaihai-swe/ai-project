# ADR 0003: Multi-Level Permission Modes, Path Rules & Command Safety

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect, Security  
**Scope:** Universal Base Agent Harness  

---

## 1. Context and Problem Statement
Autonomous agents with file editing and shell execution capabilities present critical safety risks if left unconstrained:
* Unauthorized read/write access to sensitive files (`.env`, private keys, system credentials).
* Accidental execution of destructive shell commands (`rm -rf /`, `mkfs`).
* Unintended codebase modifications during exploratory analysis.

## 2. Decision
We implement a three-tier governance architecture:
1. **Three Permission Modes**:
   - `default`: Prompts the caller/user before executing mutating operations (`write`, `edit`, `bash`, `git_commit`).
   - `auto`: Permits automated execution confined strictly to the workspace boundary.
   - `plan`: Read-only analysis mode; mutative tools are intercepted and rejected.
2. **Path Boundary Fencing**: Paths are canonicalized via `realpath()`. Any path escaping the workspace or matching denied patterns (`**/.env*`, `/etc/**`) is immediately rejected.
3. **Command Deny Regex**: Catastrophic commands are intercepted prior to execution.

## 3. Consequences

### Positive:
* Provides enterprise-grade containment and safety guarantees.
* Enables safe exploration via `plan` mode before switching to implementation.
* Prevents prompt-injection-driven exfiltration of host secrets.
