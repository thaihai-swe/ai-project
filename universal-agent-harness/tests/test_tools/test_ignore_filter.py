"""Tests for PathIgnoreFilter, EditTargetNotFoundError, and AmbiguousEditTargetError."""

from pathlib import Path

from agent_harness.tools.filesystem.ambiguous_edit_target_error import (
    AmbiguousEditTargetError,
)
from agent_harness.tools.filesystem.edit_target_not_found_error import (
    EditTargetNotFoundError,
)
from agent_harness.tools.filesystem.ignore_filter import PathIgnoreFilter


def test_edit_target_not_found_error_message() -> None:
    """Verify EditTargetNotFoundError formats message correctly."""
    err = EditTargetNotFoundError("src/main.py", "def missing():")
    assert "src/main.py" in str(err)
    assert "def missing():" in str(err)

    long_str = "x" * 100
    err_long = EditTargetNotFoundError("src/main.py", long_str)
    assert "..." in str(err_long)


def test_ambiguous_edit_target_error_message() -> None:
    """Verify AmbiguousEditTargetError formats message correctly."""
    err = AmbiguousEditTargetError("src/main.py", "counter = 0", 3)
    assert "src/main.py" in str(err)
    assert "3 times" in str(err)
    assert "replace_all=True" in str(err)


def test_default_ignored_directories(tmp_path: Path) -> None:
    """Verify unconditional suppression of default noise directories."""
    filter_engine = PathIgnoreFilter(workspace_root=tmp_path)

    for ignored_dir in [
        ".git",
        "node_modules",
        "__pycache__",
        ".venv",
        ".pytest_cache",
        ".ruff_cache",
        ".mypy_cache",
    ]:
        assert filter_engine.is_ignored(tmp_path / ignored_dir, is_dir=True)
        assert filter_engine.is_ignored(
            tmp_path / ignored_dir / "some_file.py", is_dir=False
        )
        assert filter_engine.is_ignored(Path(ignored_dir), is_dir=True)


def test_default_ignored_files(tmp_path: Path) -> None:
    """Verify unconditional suppression of default noise files."""
    filter_engine = PathIgnoreFilter(workspace_root=tmp_path)
    assert filter_engine.is_ignored(tmp_path / ".DS_Store", is_dir=False)
    assert filter_engine.is_ignored(tmp_path / "subdir" / ".DS_Store", is_dir=False)


def test_custom_patterns_and_globs(tmp_path: Path) -> None:
    """Verify matching of custom wildcards and extensions."""
    filter_engine = PathIgnoreFilter(
        workspace_root=tmp_path,
        custom_patterns=["*.log", "temp/", "/dist", "docs/**/*.draft"],
    )

    # Extension pattern
    assert filter_engine.is_ignored("app.log")
    assert filter_engine.is_ignored("nested/folder/app.log")
    assert not filter_engine.is_ignored("app.log.txt")

    # Directory-only pattern
    assert filter_engine.is_ignored("temp", is_dir=True)
    assert filter_engine.is_ignored("temp/data.csv", is_dir=False)
    assert not filter_engine.is_ignored("temp.txt", is_dir=False)

    # Anchored pattern
    assert filter_engine.is_ignored("dist/bundle.js")
    assert not filter_engine.is_ignored("subfolder/dist/bundle.js")

    # Globstar pattern
    assert filter_engine.is_ignored("docs/a/b/page.draft")
    assert not filter_engine.is_ignored("other/page.draft")


def test_negation_rules(tmp_path: Path) -> None:
    """Verify negation rules un-ignore matched paths."""
    filter_engine = PathIgnoreFilter(
        workspace_root=tmp_path,
        custom_patterns=["*.log", "!important.log"],
    )

    assert filter_engine.is_ignored("debug.log")
    assert not filter_engine.is_ignored("important.log")


def test_loads_gitignore_and_agentignore(tmp_path: Path) -> None:
    """Verify parsing of .gitignore and .agent-harness/.agentignore files."""
    # Write .gitignore
    gitignore = tmp_path / ".gitignore"
    gitignore.write_text("*.tmp\nsecret.env\n", encoding="utf-8")

    # Write .agent-harness/.agentignore
    agent_harness_dir = tmp_path / ".agent-harness"
    agent_harness_dir.mkdir(parents=True)
    agentignore = agent_harness_dir / ".agentignore"
    agentignore.write_text("internal_notes/\n*.agent_scratch\n", encoding="utf-8")

    filter_engine = PathIgnoreFilter(workspace_root=tmp_path)

    # .gitignore rules
    assert filter_engine.is_ignored("data.tmp")
    assert filter_engine.is_ignored("secret.env")
    assert not filter_engine.is_ignored("public.env")

    # .agentignore rules
    assert filter_engine.is_ignored("internal_notes", is_dir=True)
    assert filter_engine.is_ignored("internal_notes/idea.txt", is_dir=False)
    assert filter_engine.is_ignored("test.agent_scratch")
    assert not filter_engine.is_ignored("normal.py")


def test_disk_is_dir_autodetection(tmp_path: Path) -> None:
    """Verify is_dir autodetection when target exists on disk."""
    filter_engine = PathIgnoreFilter(
        workspace_root=tmp_path,
        custom_patterns=["build/"],
    )

    folder = tmp_path / "build"
    folder.mkdir()
    # is_dir=False passed, but exists on disk as dir
    assert filter_engine.is_ignored(folder, is_dir=False)
