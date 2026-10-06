"""Parameter schema for the GrepTool."""

from pydantic import BaseModel, Field


class GrepParams(BaseModel):
    """Parameters for regular expression content search."""

    pattern: str = Field(
        ...,
        description="Regular expression pattern to search for in files.",
    )
    path: str = Field(
        default=".",
        description="Base directory path to search in, relative to workspace root.",
    )
    include: str | None = Field(
        default=None,
        description="Optional glob pattern to filter target files (e.g. '*.py' or '**/*.ts').",
    )
