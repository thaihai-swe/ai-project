"""Unit tests for GrepTool and GrepParams (AC-010)."""

from pathlib import Path

import pytest

from agent_harness.tools.filesystem.grep import GrepTool


@pytest.fixture
def sample_tree(tmp_path: Path) -> Path:
    """Create a sample directory structure with valid and ignored files."""
    # Source files
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "alpha.py").write_text(
        "def compute_total():\n    return 42\n", encoding="utf-8"
    )
    (tmp_path / "src" / "beta.py").write_text(
        "def compute_discount():\n    total = compute_total()\n    return total * 0.9\n",
        encoding="utf-8",
    )
    (tmp_path / "src" / "notes.txt").write_text(
        "total items: 100\n", encoding="utf-8"
    )

    # Ignored directories
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "HEAD").write_text("ref: refs/heads/main total\n", encoding="utf-8")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "test.js").write_text("total = 5;\n", encoding="utf-8")
    (tmp_path / "__pycache__").mkdir()
    (tmp_path / "__pycache__" / "cached.py").write_text("total = 1\n", encoding="utf-8")

    # .gitignore
    (tmp_path / ".gitignore").write_text("secret.txt\n", encoding="utf-8")
    (tmp_path / "secret.txt").write_text("total secret\n", encoding="utf-8")

    # .agent-harness/.agentignore
    (tmp_path / ".agent-harness").mkdir()
    (tmp_path / ".agent-harness" / ".agentignore").write_text(
        "ignored.py\n", encoding="utf-8"
    )
    (tmp_path / "ignored.py").write_text("total ignored\n", encoding="utf-8")

    return tmp_path


@pytest.mark.asyncio
async def test_grep_dual_engine(sample_tree: Path) -> None:
    """AC-010: Test both ripgrep and Python fallback engines for identical results."""
    # 1. Ripgrep engine
    rg_tool = GrepTool(workspace_root=sample_tree, force_python_engine=False)
    rg_res = await rg_tool.execute(pattern=r"def compute_total")

    assert not rg_res.is_error
    assert not rg_res.is_mutating
    assert "src/alpha.py:1:def compute_total():" in rg_res.result

    # 2. Pure-Python crawler fallback engine
    py_tool = GrepTool(workspace_root=sample_tree, force_python_engine=True)
    py_res = await py_tool.execute(pattern=r"def compute_total")

    assert not py_res.is_error
    assert "src/alpha.py:1:def compute_total():" in py_res.result

    # Both should agree on pruning ignored files
    for res in [rg_res, py_res]:
        assert ".git" not in res.result
        assert "node_modules" not in res.result
        assert "secret.txt" not in res.result
        assert "ignored.py" not in res.result


@pytest.mark.asyncio
async def test_grep_include_filter(sample_tree: Path) -> None:
    """Verify include glob filtering limits search to matching file extensions."""
    tool = GrepTool(workspace_root=sample_tree, force_python_engine=True)

    # Search only *.py files
    py_res = await tool.execute(pattern="total", include="*.py")
    assert not py_res.is_error
    assert "src/alpha.py" in py_res.result
    assert "src/beta.py" in py_res.result
    assert "src/notes.txt" not in py_res.result

    # Search only *.txt files
    txt_res = await tool.execute(pattern="total", include="*.txt")
    assert not txt_res.is_error
    assert "src/notes.txt:1:total items: 100" in txt_res.result
    assert "src/alpha.py" not in txt_res.result


@pytest.mark.asyncio
async def test_grep_invalid_regex(sample_tree: Path) -> None:
    """Verify malformed regex pattern returns error."""
    tool = GrepTool(workspace_root=sample_tree)
    res = await tool.execute(pattern="[invalid(regex")

    assert res.is_error
    assert "Invalid regular expression" in res.result


@pytest.mark.asyncio
async def test_grep_missing_directory(tmp_path: Path) -> None:
    """Verify searching nonexistent directory returns error."""
    tool = GrepTool(workspace_root=tmp_path)
    res = await tool.execute(pattern="test", path="missing_dir")

    assert res.is_error
    assert "Directory not found: 'missing_dir'" in res.result


@pytest.mark.asyncio
async def test_grep_no_matches_returns_empty(sample_tree: Path) -> None:
    """Verify 0 matches returns empty string without error."""
    tool = GrepTool(workspace_root=sample_tree)
    res = await tool.execute(pattern="nonexistent_pattern_string")

    assert not res.is_error
    assert res.result == ""


def test_grep_metadata_and_schema() -> None:
    """Verify GrepTool metadata and schema."""
    tool = GrepTool()
    assert tool.name == "grep"
    assert not tool.is_mutating
    schema = tool.get_schema()
    assert schema["function"]["name"] == "grep"
    assert "pattern" in schema["function"]["parameters"]["properties"]
    assert "path" in schema["function"]["parameters"]["properties"]
    assert "include" in schema["function"]["parameters"]["properties"]
