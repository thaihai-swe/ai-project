"""Architectural tests enforcing SOLID single-class-per-file modularity."""

import ast
from pathlib import Path


def test_solid_single_class_per_file_in_tools_package() -> None:
    """Verifies AC-009 / LH-003: Every non-init .py module has at most 1 class."""
    tools_dir = Path(__file__).resolve().parent.parent.parent / "src" / "agent_harness" / "tools"
    assert tools_dir.exists() and tools_dir.is_dir()

    multi_class_files: list[str] = []

    for py_file in tools_dir.glob("*.py"):
        if py_file.name == "__init__.py":
            continue

        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        classes = [node.name for node in tree.body if isinstance(node, ast.ClassDef)]

        if len(classes) > 1:
            multi_class_files.append(f"{py_file.name}: {classes}")

    assert not multi_class_files, f"Violations of single-class-per-file rule: {multi_class_files}"


def test_repo_wide_single_class_per_file() -> None:
    """Verifies single-class-per-file across all agent_harness packages."""
    src_dir = Path(__file__).resolve().parent.parent.parent / "src" / "agent_harness"
    violations: list[str] = []

    for py_file in src_dir.rglob("*.py"):
        if py_file.name == "__init__.py":
            continue

        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        classes = [node.name for node in tree.body if isinstance(node, ast.ClassDef)]

        if len(classes) > 1:
            violations.append(f"{py_file.relative_to(src_dir)}: {classes}")

    assert not violations, f"Repo-wide single-class-per-file violations: {violations}"


def test_tools_package_reexports_slice2_symbols() -> None:
    """Verifies that all Slice 2 components are exported from agent_harness.tools."""
    import agent_harness.tools as pkg

    expected_symbols = [
        "BaseTool",
        "FunctionTool",
        "JSONRepairEngine",
        "ToolCatalog",
        "ToolDiffResult",
        "ToolDiffer",
        "ToolRegistry",
        "ToolResult",
        "ToolSearchParams",
        "ToolSearchTool",
        "tool",
    ]
    for sym in expected_symbols:
        assert hasattr(pkg, sym), f"Missing public symbol in agent_harness.tools: {sym}"
        assert sym in pkg.__all__, f"Symbol {sym} missing from agent_harness.tools.__all__"


def test_tools_package_reexports_filesystem_symbols() -> None:
    """Verifies that all filesystem suite components are exported (AC-012)."""
    import agent_harness.tools as pkg

    expected_symbols = [
        "AmbiguousEditTargetError",
        "BaseFilesystemTool",
        "EditParams",
        "EditTargetNotFoundError",
        "EditTool",
        "GlobParams",
        "GlobTool",
        "GrepParams",
        "GrepTool",
        "PathIgnoreFilter",
        "ReadParams",
        "ReadTool",
        "WriteParams",
        "WriteTool",
    ]
    for sym in expected_symbols:
        assert hasattr(pkg, sym), f"Missing public symbol in agent_harness.tools: {sym}"
        assert sym in pkg.__all__, f"Symbol {sym} missing from agent_harness.tools.__all__"


