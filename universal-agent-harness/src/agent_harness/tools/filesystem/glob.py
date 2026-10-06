"""Tool for discovering files matching glob patterns with noise suppression."""

from pathlib import Path
from typing import Any

from agent_harness.tools.filesystem.base_filesystem_tool import (
    BaseFilesystemTool,
)
from agent_harness.tools.filesystem.glob_params import GlobParams
from agent_harness.tools.filesystem.ignore_filter import PathIgnoreFilter
from agent_harness.tools.result import ToolResult


class GlobTool(BaseFilesystemTool):
    """Discovers filesystem paths matching glob patterns while pruning ignored trees."""

    name: str = "glob"
    description: str = (
        "Search directory trees for matching file patterns, respecting ignore rules."
    )
    is_mutating: bool = False
    parameters_schema: type[GlobParams] = GlobParams

    def __init__(
        self,
        workspace_root: Path | str | None = None,
        ignore_filter: PathIgnoreFilter | None = None,
    ) -> None:
        """Initialize GlobTool with workspace root and optional ignore filter."""
        super().__init__(workspace_root=workspace_root)
        self.ignore_filter = ignore_filter

    async def execute(self, **kwargs: Any) -> ToolResult:
        """Execute glob search with pattern matching and ignore pruning."""
        tool_call_id = kwargs.pop("tool_call_id", "")
        params = self.parameters_schema.model_validate(kwargs)

        resolved_path, error = self._resolve_path(params.path)
        if error is not None or resolved_path is None:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                result=error or "Invalid path",
            )

        if not resolved_path.exists():
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                result=f"Directory not found: '{params.path}'",
            )

        if not resolved_path.is_dir():
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                result=f"Path is not a directory: '{params.path}'",
            )

        filter_engine = self.ignore_filter or PathIgnoreFilter(
            workspace_root=self.workspace_root or resolved_path
        )

        clean_pattern = params.pattern.strip().removeprefix("./").lstrip("/")

        if not clean_pattern:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=False,
                result="",
            )

        try:
            matched_paths: list[str] = []
            base_anchor = (
                self.workspace_root if self.workspace_root is not None else resolved_path
            )
            match_dirs = clean_pattern.endswith("/")

            for item in resolved_path.glob(clean_pattern):
                if match_dirs:
                    if not item.is_dir():
                        continue
                else:
                    if not item.is_file():
                        continue

                if filter_engine.is_ignored(item, is_dir=item.is_dir()):
                    continue

                try:
                    rel_str = item.relative_to(base_anchor).as_posix()
                except ValueError:
                    rel_str = item.as_posix()
                matched_paths.append(rel_str)

            matched_paths.sort()
            result_text = "\n".join(matched_paths)

            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=False,
                result=result_text,
            )
        except (OSError, ValueError) as err:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                result=f"Glob operation failed: {err}",
            )
