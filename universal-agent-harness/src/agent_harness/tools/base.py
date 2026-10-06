"""BaseTool abstract base class for agent harness tools."""

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel

from agent_harness.tools.result import ToolResult


class BaseTool(ABC):
    """Abstract base class contract for all tools in the harness."""

    name: str
    description: str
    is_mutating: bool = False
    parameters_schema: type[BaseModel]

    def get_schema(self) -> dict[str, Any]:
        """Returns standard OpenAI/Anthropic compatible function schema."""
        if self.parameters_schema is BaseModel:
            raw_schema: dict[str, Any] = {"properties": {}, "required": []}
        else:
            raw_schema = self.parameters_schema.model_json_schema()
        clean_parameters: dict[str, Any] = {
            "type": "object",
            "properties": raw_schema.get("properties", {}),
            "required": raw_schema.get("required", []),
        }
        if "$defs" in raw_schema:
            clean_parameters["$defs"] = raw_schema["$defs"]

        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": clean_parameters,
            },
        }

    @abstractmethod
    async def execute(self, **kwargs: Any) -> ToolResult:
        """Executes the tool with validated arguments."""
