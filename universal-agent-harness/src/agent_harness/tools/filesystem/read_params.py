"""Parameter schema for the ReadTool."""

from pydantic import BaseModel, Field


class ReadParams(BaseModel):
    """Parameters for reading a file with pagination."""

    file_path: str = Field(
        ...,
        description="The relative or absolute path of the file to read.",
    )
    offset: int = Field(
        default=1,
        ge=1,
        description="The 1-indexed line number to start reading from.",
    )
    limit: int = Field(
        default=2000,
        ge=1,
        description="Maximum number of lines to return.",
    )
