"""Dynamic tool discovery meta-tool for progressive tool disclosure."""

from typing import Any

from pydantic import BaseModel

from agent_harness.tools.base import BaseTool
from agent_harness.tools.catalog import ToolCatalog
from agent_harness.tools.registry import ToolRegistry
from agent_harness.tools.result import ToolResult
from agent_harness.tools.search_params import ToolSearchParams


class ToolSearchTool(BaseTool):
    """Discovers deferred tools from the catalog and mounts them into the active registry."""

    name: str = "tool_search"
    description: str = (
        "Search the tool catalog for deferred tools by keyword or capability "
        "and mount them into the active tool loadout."
    )
    is_mutating: bool = False
    parameters_schema: type[BaseModel] = ToolSearchParams

    def __init__(self, catalog: ToolCatalog, registry: ToolRegistry) -> None:
        self._catalog = catalog
        self._registry = registry

    async def execute(
        self,
        tool_call_id: str = "",
        query: str = "",
        limit: int = 5,
        **kwargs: Any,
    ) -> ToolResult:
        """Execute tool discovery search and auto-mount matched tools."""
        matches = self._catalog.search(query=query, limit=limit)
        if not matches:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                result=f"No tools found matching '{query}'.",
                is_error=False,
            )

        mounted_lines: list[str] = [f"Mounted {len(matches)} tool(s):"]
        for tool in matches:
            self._registry.mount(tool)
            mounted_lines.append(f"- {tool.name}: {tool.description}")

        return ToolResult(
            tool_call_id=tool_call_id,
            name=self.name,
            result="\n".join(mounted_lines),
            is_error=False,
        )
