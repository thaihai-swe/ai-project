# ADR 0009: Dynamic Anthropic-Compatible Skill Loading

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect  
**Scope:** Universal Base Agent Harness  
**Reference:** `HKUDS/OpenHarness`, `anthropics/skills`

---

## 1. Context and Problem Statement
Agents require domain-specific instructions (e.g. how to write git commit messages, how to parse PDFs, how to debug unit tests, how to audit SQL queries).
If all instructions are injected into the initial system prompt:
1. System prompt consumes thousands of tokens on every single turn, even when irrelevant.
2. Models suffer from instruction dilution and confusion across conflicting domain guidelines.

## 2. Decision
We implement a **Dynamic Skill Loading Engine** (`SkillLoader`):
1. Adopts the standard `SKILL.md` format (YAML frontmatter + Markdown body) compatible with `anthropics/skills`.
2. At session initialization, the system prompt includes only a lightweight skill index (name and one-line description).
3. When the agent recognizes it needs specialized domain knowledge, it calls `skill(name="...")`.
4. The full Markdown instructions are loaded dynamically into context for subsequent turns.

## 3. Consequences

### Positive:
* Saves 80%+ of system prompt tokens during typical conversational turns.
* 100% interoperable with the open-source `anthropics/skills` repository.
* Easy for developers to add new skills by dropping a Markdown file into `.skills/`.
