"""Standardized tool execution outcome model."""

from pydantic import BaseModel, ConfigDict


class ToolResult(BaseModel):
    """Standardized tool execution outcome carrier."""

    model_config = ConfigDict(extra="forbid")

    tool_call_id: str
    name: str
    result: str = ""
    is_error: bool = False
    duration_ms: int = 0
    is_mutating: bool = False
    terminate: bool = False
