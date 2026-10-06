"""Pydantic parameter model for the tool_search meta-tool."""

from pydantic import BaseModel, ConfigDict, Field


class ToolSearchParams(BaseModel):
    """Parameters for discovering and mounting deferred tools."""

    model_config = ConfigDict(extra="forbid")

    query: str = Field(
        description="Search keywords to discover relevant tools in the catalog.",
    )
    limit: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Maximum number of tools to return.",
    )
