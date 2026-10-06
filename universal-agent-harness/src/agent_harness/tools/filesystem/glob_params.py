"""Parameter schema for the GlobTool."""

from pydantic import BaseModel, Field


class GlobParams(BaseModel):
    """Parameters for directory pattern traversal."""

    pattern: str = Field(
        ...,
        description="Glob pattern to search for (e.g. '**/*.py' or '*.txt').",
    )
    path: str = Field(
        default=".",
        description="Base directory path to search in, relative to workspace root.",
    )
