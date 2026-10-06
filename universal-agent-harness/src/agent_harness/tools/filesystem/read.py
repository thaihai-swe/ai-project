"""Tool for reading file contents with 1-indexed line numbers and pagination."""

from typing import Any

from agent_harness.tools.filesystem.base_filesystem_tool import (
    BaseFilesystemTool,
)
from agent_harness.tools.filesystem.read_params import ReadParams
from agent_harness.tools.result import ToolResult


class ReadTool(BaseFilesystemTool):
    """Reads a file with 1-indexed line numbers and pagination support."""

    name: str = "read"
    description: str = (
        "Read a file from disk with 1-indexed line numbers and pagination support."
    )
    is_mutating: bool = False
    parameters_schema: type[ReadParams] = ReadParams

    async def execute(self, **kwargs: Any) -> ToolResult:
        """Execute file reading with validated parameters."""
        tool_call_id = kwargs.pop("tool_call_id", "")
        params = self.parameters_schema.model_validate(kwargs)
        resolved_path, error = self._resolve_path(params.file_path)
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
                result=f"File not found: '{params.file_path}'",
            )

        if resolved_path.is_dir():
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                result=f"Cannot read directory '{params.file_path}'. Use glob or list.",
            )

        # Binary check: inspect first 1024 bytes
        try:
            header = resolved_path.read_bytes()[:1024]
            if b"\x00" in header:
                return ToolResult(
                    tool_call_id=tool_call_id,
                    name=self.name,
                    is_error=True,
                    result=f"Cannot read binary file '{params.file_path}'.",
                )
        except OSError as err:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                result=f"Failed to read file: {err}",
            )

        # Read text content
        try:
            content = resolved_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                result=f"Cannot read binary file '{params.file_path}'.",
            )
        except OSError as err:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                result=f"Failed to read file: {err}",
            )

        if not content:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=False,
                result="",
            )

        lines = content.splitlines()
        total_lines = len(lines)
        if params.offset > total_lines:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=False,
                result=f"Offset {params.offset} is beyond end of file ({total_lines} lines).",
            )

        start_idx = params.offset - 1
        end_idx = min(start_idx + params.limit, total_lines)
        selected_lines = lines[start_idx:end_idx]

        formatted = "\n".join(
            f"{start_idx + i + 1}: {line}" for i, line in enumerate(selected_lines)
        )
        return ToolResult(
            tool_call_id=tool_call_id,
            name=self.name,
            is_error=False,
            result=formatted,
        )
