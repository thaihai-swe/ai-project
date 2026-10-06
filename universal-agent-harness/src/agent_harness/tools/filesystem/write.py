"""Tool for writing files atomically using temporary swap file replacement."""

import os
import uuid
from pathlib import Path
from typing import Any

from agent_harness.tools.filesystem.base_filesystem_tool import (
    BaseFilesystemTool,
)
from agent_harness.tools.filesystem.write_params import WriteParams
from agent_harness.tools.result import ToolResult


class WriteTool(BaseFilesystemTool):
    """Writes content to a file atomically via swap files and buffer sync."""

    name: str = "write"
    description: str = (
        "Write content to a file atomically using temporary swap file replacement."
    )
    is_mutating: bool = True
    parameters_schema: type[WriteParams] = WriteParams

    @staticmethod
    def _write_atomic(target_path: Path, content: str) -> int:
        """Write content synchronously to hidden sibling swap file, sync, and atomic replace."""
        target_path.parent.mkdir(parents=True, exist_ok=True)
        swap_path = target_path.parent / f".tmp.{uuid.uuid4().hex}"
        encoded_content = content.encode("utf-8")

        try:
            with open(swap_path, "wb") as swap_file:
                swap_file.write(encoded_content)
                swap_file.flush()
                os.fsync(swap_file.fileno())
            os.replace(swap_path, target_path)
            return len(encoded_content)
        finally:
            if swap_path.exists():
                try:
                    swap_path.unlink()
                except OSError:
                    pass

    async def execute(self, **kwargs: Any) -> ToolResult:
        """Execute atomic file write with validated parameters."""
        tool_call_id = kwargs.pop("tool_call_id", "")
        params = self.parameters_schema.model_validate(kwargs)
        resolved_path, error = self._resolve_path(params.file_path)
        if error is not None or resolved_path is None:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                is_mutating=True,
                result=error or "Invalid path",
            )

        if resolved_path.is_dir():
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                is_mutating=True,
                result=f"Cannot write to directory '{params.file_path}'.",
            )

        try:
            bytes_written = self._write_atomic(resolved_path, params.content)
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=False,
                is_mutating=True,
                result=f"Successfully wrote {bytes_written} bytes to '{params.file_path}'.",
            )
        except OSError as err:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                is_mutating=True,
                result=f"Failed to write file '{params.file_path}': {err}",
            )
