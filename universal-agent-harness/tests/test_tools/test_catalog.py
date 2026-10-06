"""Tests for ToolCatalog deferred inventory and weighted relevance search."""

import time

from pydantic import BaseModel, Field

from agent_harness.exceptions.tool import ToolError
from agent_harness.tools.base import BaseTool
from agent_harness.tools.catalog import ToolCatalog
from agent_harness.tools.registry import ToolRegistry
from agent_harness.tools.result import ToolResult


class DummyGitStatusParams(BaseModel):
    verbose: bool = Field(default=False, description="Whether to include untracked files.")


class DummyGitStatusTool(BaseTool):
    name: str = "git_status"
    description: str = "Show the working tree status and staging area changes."
    is_mutating: bool = False
    parameters_schema: type[BaseModel] = DummyGitStatusParams

    async def execute(self, tool_call_id: str = "", **kwargs: object) -> ToolResult:
        return ToolResult(tool_call_id=tool_call_id, name=self.name, result="clean")


class DummyGitDiffParams(BaseModel):
    cached: bool = Field(default=False, description="View staged differences.")


class DummyGitDiffTool(BaseTool):
    name: str = "git_diff"
    description: str = "Show changes between commits or working tree."
    is_mutating: bool = False
    parameters_schema: type[BaseModel] = DummyGitDiffParams

    async def execute(self, tool_call_id: str = "", **kwargs: object) -> ToolResult:
        return ToolResult(tool_call_id=tool_call_id, name=self.name, result="no diff")


class DummyDatabaseBackupTool(BaseTool):
    name: str = "database_backup"
    description: str = "Create a snapshot dump of postgres database."
    is_mutating: bool = True
    parameters_schema: type[BaseModel] = BaseModel

    async def execute(self, tool_call_id: str = "", **kwargs: object) -> ToolResult:
        return ToolResult(tool_call_id=tool_call_id, name=self.name, result="dump created")


def test_deferred_tools_isolation() -> None:
    """Verifies AC-001: Deferred tools in ToolCatalog do not appear in active ToolRegistry."""
    registry = ToolRegistry()
    catalog = ToolCatalog()

    tool = DummyGitStatusTool()
    catalog.register(tool)

    assert catalog.has_tool("git_status") is True
    assert len(catalog.list_tools()) == 1

    # Active registry has zero schemas initially
    active_schemas = registry.list_schemas()
    assert len(active_schemas) == 0
    assert not registry.has_tool("git_status")


def test_catalog_get_and_duplicate_rejection() -> None:
    """Verifies retrieval, missing tool error, and duplicate name rejection."""
    catalog = ToolCatalog()
    tool = DummyGitStatusTool()
    catalog.register(tool)

    assert catalog.get("git_status") is tool

    # Missing tool raises ToolError
    try:
        catalog.get("unknown_tool")
        assert False, "Expected ToolError"
    except ToolError as exc:
        assert "not found" in str(exc)

    # Duplicate registration raises ValueError
    try:
        catalog.register(DummyGitStatusTool())
        assert False, "Expected ValueError"
    except ValueError as exc:
        assert "already registered" in str(exc)


def test_catalog_search_relevance() -> None:
    """Verifies AC-003: Search ranks matches by name, description, schema properties."""
    catalog = ToolCatalog()
    catalog.register(DummyGitStatusTool())
    catalog.register(DummyGitDiffTool())
    catalog.register(DummyDatabaseBackupTool())

    # Search query 'git' should match git_status and git_diff first
    results = catalog.search("git", limit=5)
    result_names = [t.name for t in results]
    assert len(results) == 2
    assert "git_status" in result_names
    assert "git_diff" in result_names
    assert "database_backup" not in result_names

    # Search by parameter description keyword 'untracked'
    untracked_matches = catalog.search("untracked")
    assert len(untracked_matches) == 1
    assert untracked_matches[0].name == "git_status"

    # Search with limit=1 returns only top match
    top_matches = catalog.search("git", limit=1)
    assert len(top_matches) == 1


def test_catalog_search_zero_matches() -> None:
    """Verifies AC-003: Zero matches or empty queries return empty list."""
    catalog = ToolCatalog()
    catalog.register(DummyGitStatusTool())

    assert catalog.search("") == []
    assert catalog.search("   ") == []
    assert catalog.search("completely_irrelevant_token_xyz") == []


def test_catalog_search_performance() -> None:
    """Verifies AC-010: Search across 100 tools completes within 5.0ms budget."""
    catalog = ToolCatalog()

    # Register 100 synthetic tools
    for i in range(100):
        class SyntheticTool(BaseTool):
            name: str = f"tool_{i}"
            description: str = f"Synthetic utility number {i} performing operations."
            is_mutating: bool = False
            parameters_schema: type[BaseModel] = BaseModel

            async def execute(self, tool_call_id: str = "", **kwargs: object) -> ToolResult:
                return ToolResult(tool_call_id=tool_call_id, name=self.name, result="ok")

        catalog.register(SyntheticTool())

    start = time.perf_counter()
    matches = catalog.search("synthetic 42", limit=5)
    duration_ms = (time.perf_counter() - start) * 1000.0

    assert len(matches) > 0
    assert duration_ms < 5.0, f"Search took {duration_ms:.2f}ms >= 5.0ms"
