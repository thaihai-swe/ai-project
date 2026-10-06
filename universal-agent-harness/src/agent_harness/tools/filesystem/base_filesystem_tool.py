"""Base class for filesystem tools with workspace boundary containment."""

from pathlib import Path

from agent_harness.tools.base import BaseTool


class BaseFilesystemTool(BaseTool):
    """Abstract base class for filesystem tools operating on workspace paths."""

    def __init__(self, workspace_root: Path | str | None = None) -> None:
        """Initialize tool with optional workspace root confinement."""
        self.workspace_root = (
            Path(workspace_root).resolve() if workspace_root is not None else None
        )

    def _resolve_path(self, file_path: str) -> tuple[Path | None, str | None]:
        """Resolve path and verify workspace root containment."""
        raw_path = Path(file_path)
        if self.workspace_root is not None:
            resolved = (
                raw_path.resolve()
                if raw_path.is_absolute()
                else (self.workspace_root / raw_path).resolve()
            )
            try:
                resolved.relative_to(self.workspace_root)
            except ValueError:
                return (
                    None,
                    f"Access denied: Path '{file_path}' traverses outside workspace root.",
                )
            return resolved, None
        return raw_path.resolve(), None
