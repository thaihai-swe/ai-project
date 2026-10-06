"""Schema diff outcome model for turn-level prompt cache management."""

from pydantic import BaseModel, ConfigDict, Field


class ToolDiffResult(BaseModel):
    """Result of diffing two tool schema lists between conversation turns."""

    model_config = ConfigDict(extra="forbid")

    added: list[str] = Field(default_factory=list, description="Names of tools added in current turn.")
    removed: list[str] = Field(default_factory=list, description="Names of tools removed in current turn.")
    modified: list[str] = Field(default_factory=list, description="Names of tools whose schemas were modified.")
    unchanged: list[str] = Field(default_factory=list, description="Names of tools whose schemas are identical.")

    @property
    def has_changes(self) -> bool:
        """Returns True if any tool was added, removed, or modified."""
        return bool(self.added or self.removed or self.modified)
