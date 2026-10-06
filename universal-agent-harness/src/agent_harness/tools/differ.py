"""Turn-level tool schema difference engine."""

import json
from typing import Any

from agent_harness.tools.diff_result import ToolDiffResult


class ToolDiffer:
    """Calculates diffs between tool schema snapshots across turns."""

    @staticmethod
    def _extract_name(schema: dict[str, Any]) -> str:
        """Extracts the tool name from OpenAI or Anthropic format schema."""
        if "function" in schema and isinstance(schema["function"], dict):
            return str(schema["function"].get("name", ""))
        return str(schema.get("name", ""))

    def diff(
        self,
        previous_schemas: list[dict[str, Any]],
        current_schemas: list[dict[str, Any]],
    ) -> ToolDiffResult:
        """Compares previous and current tool schema lists.

        Returns:
            ToolDiffResult detailing added, removed, modified, and unchanged tools.
        """
        prev_map = {
            self._extract_name(s): json.dumps(s, sort_keys=True)
            for s in previous_schemas
        }
        curr_map = {
            self._extract_name(s): json.dumps(s, sort_keys=True)
            for s in current_schemas
        }

        prev_names = set(prev_map.keys())
        curr_names = set(curr_map.keys())

        added = sorted(curr_names - prev_names)
        removed = sorted(prev_names - curr_names)
        modified: list[str] = []
        unchanged: list[str] = []

        for name in sorted(prev_names & curr_names):
            if prev_map[name] == curr_map[name]:
                unchanged.append(name)
            else:
                modified.append(name)

        return ToolDiffResult(
            added=added,
            removed=removed,
            modified=modified,
            unchanged=unchanged,
        )
