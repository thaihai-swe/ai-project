"""Unit tests for GlobTool and GlobParams (AC-009)."""

from pathlib import Path

import pytest

from agent_harness.tools.filesystem.glob import GlobTool


@pytest.mark.asyncio
async def test_glob_filtering(tmp_path: Path) -> None:
    """AC-009: Verify recursive traversal suppresses VCS noise, caches, and ignore files."""
    # Create legitimate source files
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").touch()
    (tmp_path / "src" / "utils.py").touch()
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_main.py").touch()

    # Create ignored default directories and files
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "config").touch()
    (tmp_path / "node_modules" / "express").mkdir(parents=True)
    (tmp_path / "node_modules" / "express" / "index.js").touch()
    (tmp_path / "__pycache__").mkdir()
    (tmp_path / "__pycache__" / "main.cpython-312.pyc").touch()
    (tmp_path / ".venv" / "bin").mkdir(parents=True)
    (tmp_path / ".venv" / "bin" / "python").touch()
    (tmp_path / ".DS_Store").touch()

    # Create repository .gitignore
    (tmp_path / ".gitignore").write_text("*.secret\nbuild/\n", encoding="utf-8")
    (tmp_path / "keys.secret").touch()
    (tmp_path / "build").mkdir()
    (tmp_path / "build" / "bundle.js").touch()

    # Create .agent-harness/.agentignore
    (tmp_path / ".agent-harness").mkdir()
    (tmp_path / ".agent-harness" / ".agentignore").write_text(
        "*.tmp\nscratch/\n", encoding="utf-8"
    )
    (tmp_path / "output.tmp").touch()
    (tmp_path / "scratch").mkdir()
    (tmp_path / "scratch" / "draft.txt").touch()

    tool = GlobTool(workspace_root=tmp_path)
    res = await tool.execute(pattern="**/*")

    assert not res.is_error
    assert not res.is_mutating
    lines = res.result.splitlines()

    # Assert valid files are present in alphabetical order
    expected_matches = [
        ".agent-harness/.agentignore",
        ".gitignore",
        "src/main.py",
        "src/utils.py",
        "tests/test_main.py",
    ]
    assert lines == expected_matches

    # Assert noise files are pruned
    assert ".git/config" not in res.result
    assert "node_modules" not in res.result
    assert "__pycache__" not in res.result
    assert ".venv" not in res.result
    assert ".DS_Store" not in res.result
    assert "keys.secret" not in res.result
    assert "build" not in res.result
    assert "output.tmp" not in res.result
    assert "scratch" not in res.result


@pytest.mark.asyncio
async def test_glob_specific_pattern_and_path(tmp_path: Path) -> None:
    """Verify globbing with specific pattern and scoped path."""
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "alpha.py").touch()
    (tmp_path / "src" / "beta.py").touch()
    (tmp_path / "src" / "readme.txt").touch()

    tool = GlobTool(workspace_root=tmp_path)
    res = await tool.execute(pattern="*.py", path="src")

    assert not res.is_error
    assert res.result.splitlines() == ["src/alpha.py", "src/beta.py"]


@pytest.mark.asyncio
async def test_glob_no_matches_returns_empty(tmp_path: Path) -> None:
    """Verify glob with no matching files returns clean empty output."""
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").touch()

    tool = GlobTool(workspace_root=tmp_path)
    res = await tool.execute(pattern="*.md")

    assert not res.is_error
    assert res.result == ""
    assert res.result.splitlines() == []


@pytest.mark.asyncio
async def test_glob_nonexistent_directory(tmp_path: Path) -> None:
    """Verify globbing against nonexistent directory returns error."""
    tool = GlobTool(workspace_root=tmp_path)
    res = await tool.execute(pattern="*.*", path="missing_folder")

    assert res.is_error
    assert "Directory not found: 'missing_folder'" in res.result


@pytest.mark.asyncio
async def test_glob_workspace_confinement(tmp_path: Path) -> None:
    """Verify traversal outside workspace root is blocked."""
    tool = GlobTool(workspace_root=tmp_path)
    res = await tool.execute(pattern="*", path="../")

    assert res.is_error
    assert "Access denied" in res.result


def test_glob_tool_metadata_and_schema() -> None:
    """Verify GlobTool metadata and schema."""
    tool = GlobTool()
    assert tool.name == "glob"
    assert not tool.is_mutating
    schema = tool.get_schema()
    assert schema["function"]["name"] == "glob"
    assert "pattern" in schema["function"]["parameters"]["properties"]
    assert "path" in schema["function"]["parameters"]["properties"]
