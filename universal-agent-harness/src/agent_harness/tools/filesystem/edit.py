"""Tool for editing file contents with exact substring matching and uniqueness checks."""

from typing import Any

from agent_harness.tools.filesystem.ambiguous_edit_target_error import (
    AmbiguousEditTargetError,
)
from agent_harness.tools.filesystem.base_filesystem_tool import (
    BaseFilesystemTool,
)
from agent_harness.tools.filesystem.edit_params import EditParams
from agent_harness.tools.filesystem.edit_target_not_found_error import (
    EditTargetNotFoundError,
)
from agent_harness.tools.filesystem.write import WriteTool
from agent_harness.tools.result import ToolResult


class EditTool(BaseFilesystemTool):
    """Edits a file by performing exact substring replacement."""

    name: str = "edit"
    description: str = (
        "Edit a file by performing exact substring replacement with uniqueness enforcement."
    )
    is_mutating: bool = True
    parameters_schema: type[EditParams] = EditParams

    async def execute(self, **kwargs: Any) -> ToolResult:
        """Execute surgical edit with validated parameters."""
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

        if not resolved_path.exists():
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                is_mutating=True,
                result=f"File not found: '{params.file_path}'",
            )

        if resolved_path.is_dir():
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                is_mutating=True,
                result=f"Cannot edit directory '{params.file_path}'.",
            )

        try:
            content = resolved_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                is_mutating=True,
                result=f"Cannot edit binary file '{params.file_path}'.",
            )
        except OSError as err:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                is_mutating=True,
                result=f"Failed to read file: {err}",
            )

        match_count = content.count(params.old_string)
        if match_count == 0:
            not_found_err = EditTargetNotFoundError(params.file_path, params.old_string)
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                is_mutating=True,
                result=str(not_found_err),
            )

        if match_count > 1 and not params.replace_all:
            err_ambiguous = AmbiguousEditTargetError(
                params.file_path, params.old_string, match_count
            )
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                is_mutating=True,
                result=str(err_ambiguous),
            )

        if params.replace_all:
            new_content = content.replace(params.old_string, params.new_string)
            replaced_count = match_count
        else:
            new_content = content.replace(params.old_string, params.new_string, 1)
            replaced_count = 1

        try:
            WriteTool._write_atomic(resolved_path, new_content)
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=False,
                is_mutating=True,
                result=f"Successfully replaced {replaced_count} occurrence(s) in '{params.file_path}'.",
            )
        except OSError as err:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                is_mutating=True,
                result=f"Failed to write edited file '{params.file_path}': {err}",
            )
