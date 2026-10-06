"""Deferred tool inventory and weighted relevance search scoring."""

import re
from typing import Any

from agent_harness.exceptions.tool import ToolError
from agent_harness.tools.base import BaseTool


class ToolCatalog:
    """Manages deferred Tier-2 tools and performs relevance-ranked text searches."""

    def __init__(self) -> None:
        self._tools: dict[str, BaseTool] = {}
        self._search_index: dict[str, dict[str, set[str]]] = {}

    def register(self, tool: BaseTool) -> None:
        """Register a deferred tool in the catalog.

        Raises:
            ValueError: If a tool with the same name already exists.
        """
        if tool.name in self._tools:
            raise ValueError(f"Tool '{tool.name}' is already registered in the catalog.")
        self._tools[tool.name] = tool
        self._search_index[tool.name] = self._build_tool_index(tool)

    def get(self, name: str) -> BaseTool:
        """Retrieve a tool from the catalog by name.

        Raises:
            ToolError: If the tool is not found.
        """
        if name not in self._tools:
            raise ToolError(f"Tool '{name}' not found in catalog.")
        return self._tools[name]

    def has_tool(self, name: str) -> bool:
        """Check if a tool exists in the catalog."""
        return name in self._tools

    def list_tools(self) -> list[BaseTool]:
        """List all deferred tools stored in the catalog."""
        return list(self._tools.values())

    def search(self, query: str, limit: int = 5) -> list[BaseTool]:
        """Search deferred tools using weighted relevance scoring.

        Tokens in query are matched against:
        - Tool name (weight: 3.0)
        - Tool description (weight: 2.0)
        - Tool parameter names and descriptions (weight: 1.0)

        Args:
            query: User or LLM search query string.
            limit: Maximum number of tools to return.

        Returns:
            List of matching tools ordered by score descending.
        """
        raw_tokens = re.findall(r"[a-zA-Z0-9]+", query.lower())
        if not raw_tokens or limit <= 0:
            return []

        query_tokens = set(raw_tokens)
        query_clean = query.strip().lower()
        if query_clean:
            query_tokens.add(query_clean)
        scored_tools: list[tuple[float, str, BaseTool]] = []

        for name, tool in self._tools.items():
            index = self._search_index.get(name, {})
            name_tokens = index.get("name", set())
            desc_tokens = index.get("desc", set())
            param_tokens = index.get("param", set())

            name_overlap = query_tokens.intersection(name_tokens)
            desc_overlap = query_tokens.intersection(desc_tokens)
            param_overlap = query_tokens.intersection(param_tokens)

            score = (
                len(name_overlap) * 3.0
                + len(desc_overlap) * 2.0
                + len(param_overlap) * 1.0
            )

            if score > 0.0:
                scored_tools.append((score, name, tool))

        # Sort descending by score, ascending by name for deterministic ordering
        scored_tools.sort(key=lambda item: (-item[0], item[1]))

        return [item[2] for item in scored_tools[:limit]]

    def _build_tool_index(self, tool: BaseTool) -> dict[str, set[str]]:
        """Extract searchable lowercase tokens from tool metadata."""
        name_tokens = set(re.findall(r"[a-zA-Z0-9]+", tool.name.lower()))
        name_tokens.add(tool.name.lower())

        desc_tokens = set(re.findall(r"[a-zA-Z0-9]+", tool.description.lower()))
        param_tokens: set[str] = set()

        try:
            schema_dict = tool.get_schema()
            fn_dict: dict[str, Any] = schema_dict.get("function", {})
            params_dict: dict[str, Any] = fn_dict.get("parameters", {})
            props: dict[str, Any] = params_dict.get("properties", {})

            for prop_name, prop_data in props.items():
                param_tokens.update(re.findall(r"[a-zA-Z0-9]+", prop_name.lower()))
                param_tokens.add(prop_name.lower())
                if isinstance(prop_data, dict):
                    prop_desc = str(prop_data.get("description", ""))
                    param_tokens.update(re.findall(r"[a-zA-Z0-9]+", prop_desc.lower()))
        except (AttributeError, TypeError):
            pass

        return {
            "name": name_tokens,
            "desc": desc_tokens,
            "param": param_tokens,
        }
