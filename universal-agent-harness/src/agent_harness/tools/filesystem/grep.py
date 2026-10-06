"""Tool for searching file contents using dual-engine regular expression matching."""

import asyncio
import fnmatch
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

from agent_harness.tools.filesystem.base_filesystem_tool import (
    BaseFilesystemTool,
)
from agent_harness.tools.filesystem.grep_params import GrepParams
from agent_harness.tools.filesystem.ignore_filter import PathIgnoreFilter
from agent_harness.tools.result import ToolResult


class GrepTool(BaseFilesystemTool):
    """Searches file contents using ripgrep when available, falling back to Python."""

    name: str = "grep"
    description: str = (
        "Search file contents using regular expressions, with ripgrep acceleration and Python fallback."
    )
    is_mutating: bool = False
    parameters_schema: type[GrepParams] = GrepParams

    def __init__(
        self,
        workspace_root: Path | str | None = None,
        ignore_filter: PathIgnoreFilter | None = None,
        force_python_engine: bool = False,
    ) -> None:
        """Initialize GrepTool with workspace root and optional engine override."""
        super().__init__(workspace_root=workspace_root)
        self.ignore_filter = ignore_filter
        self.force_python_engine = force_python_engine

    def _search_rg(
        self,
        resolved_path: Path,
        base_anchor: Path,
        pattern: str,
        include: str | None,
    ) -> list[str] | None:
        """Search contents using system ripgrep binary."""
        rg_binary = shutil.which("rg")
        if not rg_binary:
            return None

        cmd = [
            rg_binary,
            "--line-number",
            "--no-heading",
            "--color",
            "never",
        ]

        for ignored in [
            ".git",
            "node_modules",
            "__pycache__",
            ".venv",
            ".pytest_cache",
            ".ruff_cache",
            ".mypy_cache",
        ]:
            cmd.extend(["-g", f"!{ignored}"])
        cmd.extend(["-g", "!.DS_Store"])

        agentignore = (
            self.workspace_root / ".agent-harness" / ".agentignore"
            if self.workspace_root
            else resolved_path / ".agent-harness" / ".agentignore"
        )
        if agentignore.is_file():
            cmd.extend(["--ignore-file", str(agentignore)])

        if include:
            cmd.extend(["-g", include])

        cmd.extend(["--", pattern, "."])

        try:
            proc = subprocess.run(
                cmd,
                cwd=str(resolved_path),
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError:
            return None

        if proc.returncode == 1:
            return []
        if proc.returncode != 0:
            return None

        lines = proc.stdout.splitlines()
        formatted: list[str] = []
        for line in lines:
            parts = line.split(":", 2)
            if len(parts) != 3:
                continue
            rel_target = parts[0].removeprefix("./")
            full_path = (resolved_path / rel_target).resolve()
            try:
                display_path = full_path.relative_to(base_anchor).as_posix()
            except ValueError:
                display_path = full_path.as_posix()
            formatted.append(f"{display_path}:{parts[1]}:{parts[2]}")

        formatted.sort()
        return formatted

    def _search_python(
        self,
        resolved_path: Path,
        base_anchor: Path,
        compiled_pattern: re.Pattern[str],
        include: str | None,
        filter_engine: PathIgnoreFilter,
    ) -> list[str]:
        """Search contents using pure-Python directory traversal."""
        matches: list[str] = []
        for root, dirs, files in os.walk(resolved_path):
            root_path = Path(root)
            dirs[:] = [
                d
                for d in dirs
                if not filter_engine.is_ignored(root_path / d, is_dir=True)
            ]

            for file_name in files:
                file_path = root_path / file_name
                if filter_engine.is_ignored(file_path, is_dir=False):
                    continue

                try:
                    rel_path = file_path.relative_to(base_anchor).as_posix()
                except ValueError:
                    rel_path = file_path.as_posix()

                if (
                    include
                    and not fnmatch.fnmatch(file_name, include)
                    and not fnmatch.fnmatch(rel_path, include)
                    and not file_path.match(include)
                ):
                    continue

                try:
                    with open(file_path, "rb") as f_bytes:
                        if b"\x00" in f_bytes.read(4096):
                            continue
                except OSError:
                    continue

                try:
                    with open(
                        file_path, "r", encoding="utf-8", errors="replace"
                    ) as f_text:
                        for line_idx, line in enumerate(f_text, start=1):
                            line_clean = line.rstrip("\r\n")
                            if compiled_pattern.search(line_clean):
                                matches.append(f"{rel_path}:{line_idx}:{line_clean}")
                except OSError:
                    continue

        matches.sort()
        return matches

    async def execute(self, **kwargs: Any) -> ToolResult:
        """Execute regex content search across matching files."""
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

        try:
            compiled_pattern = re.compile(params.pattern)
        except re.error as err:
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                is_error=True,
                result=f"Invalid regular expression '{params.pattern}': {err}",
            )

        base_anchor = (
            self.workspace_root if self.workspace_root is not None else resolved_path
        )
        filter_engine = self.ignore_filter or PathIgnoreFilter(
            workspace_root=self.workspace_root or resolved_path
        )

        matches: list[str] | None = None
        if not self.force_python_engine:
            matches = await asyncio.to_thread(
                self._search_rg,
                resolved_path,
                base_anchor,
                params.pattern,
                params.include,
            )

        if matches is None:
            matches = await asyncio.to_thread(
                self._search_python,
                resolved_path,
                base_anchor,
                compiled_pattern,
                params.include,
                filter_engine,
            )

        return ToolResult(
            tool_call_id=tool_call_id,
            name=self.name,
            is_error=False,
            result="\n".join(matches),
        )
