"""Lifecycle CLI command handlers: init and status."""

from pathlib import Path

from core._lib.artifacts import list_features, read_feature_status
from core._lib.routing_metadata import load_routes
from core.harness.lifecycle import Lifecycle
from core.context_state import atomic_write
from core.handlers.common import (
    _resolve_root,
    _result,
    session_budget_details,
    session_budget_warnings,
)
from core.harness.config import HarnessConfig


def init(args):
    """Initialize deterministic CoreBase SpecHarness repository scaffolding."""
    root = _resolve_root(args, allow_uninitialized=True)
    directories = [
        "corebase-specharness/memories/repo", "corebase-specharness/memories/domain", "corebase-specharness/project",
        "artifacts/features",
    ]
    seeds = [
        "corebase-specharness/memories/repo/core-policies.md",
        "corebase-specharness/memories/repo/learned-heuristics.md",
        "corebase-specharness/memories/repo/project-knowledge-base.md",
        "corebase-specharness/memories/repo/adr-log.md",
        "corebase-specharness/project/architecture.md",
        "corebase-specharness/project/product-sense.md",
        "corebase-specharness/project/project-constraints.md",
        "corebase-specharness/project/glossary.md",
    ]
    writes = []
    if not args.dry_run:
        for relative in directories:
            (root / relative).mkdir(parents=True, exist_ok=True)
        for relative in seeds:
            path = root / relative
            if not path.exists():
                atomic_write(path, f"# {path.stem.replace('-', ' ').title()}\n\n[USER REVIEW NEEDED]\n")
                writes.append(relative)

    initialized = (root / "corebase-specharness/memories/repo/core-policies.md").exists()
    stack_markers = {
        "node": ["package.json"],
        "python": ["pyproject.toml", "requirements.txt", "setup.py"],
        "go": ["go.mod"],
        "rust": ["Cargo.toml"],
        "java": ["pom.xml", "build.gradle", "build.gradle.kts"],
    }
    detected_stacks = [
        name for name, markers in stack_markers.items()
        if any((root / marker).is_file() for marker in markers)
    ]
    native_instructions = [
        name for name in ("CLAUDE.md", ".cursorrules", ".windsurfrules", ".github/copilot-instructions.md")
        if (root / name).is_file()
    ]
    unknowns = []
    if not detected_stacks:
        unknowns.append("repository stack")
    return _result("init", artifacts=writes, next_action="/starter-init", details={
        "root": str(root), "initialized": initialized, "dry_run": args.dry_run,
        "onboarding_readiness": {
            "detected_stacks": detected_stacks,
            "portable_router": "AGENTS.md" if (root / "AGENTS.md").is_file() else "",
            "preserved_native_instruction_files": native_instructions,
            "unknowns": unknowns,
            "recommended_next_skill": "/starter-init",
        },
    })


def _valid_handoffs(root, feature):
    machine = Lifecycle(HarnessConfig(root / "corebase-specharness/project/harness-config.yaml"))
    raw = read_feature_status(root, feature).get("phase", "").strip()
    current = raw if raw in machine.states else ""
    routes = [row for row in load_routes(root).get("skills", []) if isinstance(row, dict)]
    current_route = next(
        (row for row in routes if row.get("exit") == current or row.get("enter") == current),
        None,
    )
    legal_enter = []
    for row in routes:
        enter = (row.get("enter") or "").strip()
        if not enter:
            continue
        ok, _ = machine.check_state_transition(current, enter)
        if ok and row.get("skill"):
            legal_enter.append(row["skill"])
    return {
        "current_state": current or None,
        "declared_handoffs": list((current_route or {}).get("handoff") or []),
        "legal_enter_skills": legal_enter,
        "note": "These are valid next skills, not a chosen next skill.",
    }


def status(args):
    """Report feature state without generating operational artifacts."""
    root = _resolve_root(args)
    features = list_features(root)
    if args.feature:
        features = [item for item in features if item.get("slug") == args.feature]
    blockers = [item.get("slug", "") for item in features if item.get("has_blocker")]
    next_action = features[0].get("next_step", "") if len(features) == 1 else "python3 corebase-specharness/scripts/core/cli.py status"
    warnings = [f"Blocker: {slug}" for slug in blockers]
    details = {"features": features, "dry_run": args.dry_run}
    if args.feature:
        report = session_budget_details(root, args.feature)
        details["session_budget"] = report
        warnings.extend(session_budget_warnings(report))
    if getattr(args, "next", False):
        if not args.feature:
            raise ValueError("status --next requires --feature")
        details["next"] = _valid_handoffs(root, args.feature)
        next_action = "Inspect details.next.declared_handoffs; do not treat this as a chosen skill"
    return _result("status", feature=args.feature, warnings=warnings,
                   next_action=next_action, details=details)
