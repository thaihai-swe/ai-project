"""Parameter schema for the WriteTool."""

from pydantic import BaseModel, Field


class WriteParams(BaseModel):
    """Parameters for writing content to a file."""

    file_path: str = Field(
        ...,
        description="The relative or absolute path of the file to write.",
    )
    content: str = Field(
        ...,
        description="The complete file content to write.",
    )
