"""Parameter schema for the EditTool."""

from pydantic import BaseModel, Field


class EditParams(BaseModel):
    """Parameters for editing a file with exact string matching."""

    file_path: str = Field(
        ...,
        description="The relative or absolute path of the file to edit.",
    )
    old_string: str = Field(
        ...,
        description="Exact substring to find and replace.",
    )
    new_string: str = Field(
        ...,
        description="Replacement string.",
    )
    replace_all: bool = Field(
        default=False,
        description="Whether to replace all occurrences if multiple matches exist.",
    )
