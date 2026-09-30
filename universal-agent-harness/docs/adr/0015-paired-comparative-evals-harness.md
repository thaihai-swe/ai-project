# ADR 0015: Paired Comparative Behavioral Evaluation Harness

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect, QA  
**Scope:** Universal Base Agent Harness  
**References:** `@earendil-works/pi-evals`, `vitest-evals`, OpenAI Evals

---

## 1. Context and Problem Statement
Evaluating agent behavior is notoriously noisy. Single-arm benchmarks (e.g. running 50 tasks and reporting 74% pass rate) suffer from high variance, model stochasticity, and prompt drift. When introducing an enhancement (such as a new skill, prompt-cache alignment, or lazy tool loading), single-arm testing cannot definitively prove whether the change produced real statistical lift or mere statistical noise.

## 2. Decision
We implement an in-tree **Paired Comparative Evaluation Harness (`evals/`)**:

```
┌────────────────────────────────────────────────────────────────────────┐
│                      PAIRED COHORT EVALUATION RUNNER                   │
├────────────────────────────────────────────────────────────────────────┤
│ Tasks: T1, T2, ..., Tn                                                 │
│ Repetitions: R = 3 (Alternating order to eliminate order bias)         │
├────────────────────────────────────────────────────────────────────────┤
│       ARM A: Control                     ARM B: Treatment              │
│       (e.g., without_skills)             (e.g., with_skills)           │
│              │                                  │                      │
│              ▼                                  ▼                      │
│   Isolated Rootless Container        Isolated Rootless Container       │
│   Tool Sandbox (read, write, test)   Tool Sandbox (read, write, test)  │
│              │                                  │                      │
│              └─────────────────┬────────────────┘                      │
│                                ▼                                       │
│                    Deterministic Output Judge                          │
│                                │                                       │
│                                ▼                                       │
│                    Paired Lift & Delta Report                          │
│         (Pass Rate Lift %, Token Delta %, Latency Delta %)             │
└────────────────────────────────────────────────────────────────────────┘
```

### Key Technical Pillars:
1. **Identical Cohort Planning**:
   - The runner plans all arms before execution: `(case_id, variant, model, run_number)`.
   - Alternates execution order (`Control -> Treatment`, then `Treatment -> Control`) to eliminate provider-side prompt cache or rate limit bias.
2. **Paired Scoring & Lift Calculation**:
   - A task contributes to pass-rate lift *only* when both the Control and Treatment arms execute to completion.
   - If any arm experiences an infrastructure failure or times out, the pair is marked `BLOCKED`, and headline lift figures are strictly withheld.
3. **Isolated Rootless Container Execution**:
   - Every eval run executes inside a fresh, unprivileged Docker container with dropped UID, pristine filesystem, and dedicated session directory.
4. **Structured Output & State Judges**:
   - Uses deterministic judges verifying filesystem state, git diffs, unit test exit codes, and JSON outputs rather than subjective LLM-as-a-judge scoring.

## 3. Consequences
### Positive:
* Provides mathematically rigorous, noise-resistant proof of agent capabilities.
* Automatically surfaces negative deltas, saturated controls, and flaky test cases.
* Prevents broken agent updates from merging into production.
