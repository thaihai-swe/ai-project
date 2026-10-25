# Project Tech Stack

> Ownership: `Adopter-owned`
> Status: `[USER REVIEW NEEDED]`

## Repository Type

- This repository is a design/documentation archive for a proposed Python SDK; README.md says it does not contain the SDK implementation, executable tests, example applications, or deployment packages.
- The repository also vendors CoreBase SpecHarness tooling under `corebase-specharness/scripts/core/`.
- Stack-marker scan: no `package.json`, `pyproject.toml`, `go.mod`, or `Cargo.toml` found.

## Languages & Runtimes

| Language | Version | Purpose | Package Manager |
| - | - | - | - |
| Markdown | N/A | Product, requirements, architecture, and design records | N/A |
| Python | 3.10+ (documented requirement for bundled SpecHarness tooling; actual runtime not checked) | CoreBase SpecHarness CLI and scripts only | None declared in this repository |

## Frameworks

| Framework | Version | Purpose | Docs |
| - | - | - | - |
| None detected | — | No application framework or SDK implementation is present | README.md |

## Key Dependencies

| Package | Version | Purpose | Notes |
| - | - | - | - |
| Python standard library | Runtime-provided | Bundled CoreBase SpecHarness tooling | `corebase-specharness/project/tool-providers.md` states the base tooling uses Python 3.10+ and standard tools; no dependency manifest was found. |

## Internal Libraries & Utilities

| Module | Path | Purpose | Key Exports |
| - | - | - | - |
| CoreBase SpecHarness CLI | `corebase-specharness/scripts/core/` | Harness workflow commands and diagnostics | See `cli.py`; not the proposed Universal Agent Harness SDK |

## External APIs

| API | Base URL | Auth | Rate Limit | SDK |
| - | - | - | - | - |
| None configured in this repository | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` | `[UNKNOWN]` |

## Databases & Storage

| Store | Type | Purpose | Access Pattern |
| - | - | - | - |
| None configured for the proposed SDK | — | Storage backends are described as future optional adapters | Design only |

## Infrastructure & Services

| Service | Type | Purpose | Notes |
| - | - | - | - |
| None configured | — | Deployment target for the proposed SDK is not established | `[UNKNOWN]` |

## Development Tools

| Tool | Purpose | Config File | Key Commands |
| - | - | - | - |
| CoreBase SpecHarness CLI | Repository workflow and memory diagnostics | `corebase-specharness/project/harness-config.yaml` | `python3 corebase-specharness/scripts/core/cli.py init --json`; `memory-audit --json` |

## Environment Variables

No project `.env.example` or declared environment-variable inventory was found. `[UNKNOWN]`

## Version Pinning Policy

- Proposed SDK dependency policy: `[UNKNOWN]`; no package manifests exist.
- Bundled SpecHarness runtime requirement is documented as Python 3.10+; exact version pinning is not declared.
