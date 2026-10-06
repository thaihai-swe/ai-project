"""Tests for ToolDiffer and ToolDiffResult schema diffing engine."""

import time
from typing import Any

from agent_harness.tools.diff_result import ToolDiffResult
from agent_harness.tools.differ import ToolDiffer


def _make_schema(name: str, desc: str = "desc", prop: str = "p1") -> dict[str, Any]:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": desc,
            "parameters": {
                "type": "object",
                "properties": {prop: {"type": "string"}},
                "required": [prop],
            },
        },
    }


def test_diff_no_changes() -> None:
    """Verifies AC-006: Identical schemas detect zero delta."""
    differ = ToolDiffer()
    s1 = [_make_schema("tool_a"), _make_schema("tool_b")]
    s2 = [_make_schema("tool_a"), _make_schema("tool_b")]

    result: ToolDiffResult = differ.diff(s1, s2)
    assert not result.has_changes
    assert result.added == []
    assert result.removed == []
    assert result.modified == []
    assert sorted(result.unchanged) == ["tool_a", "tool_b"]


def test_diff_added_and_removed() -> None:
    """Verifies AC-006: Added and removed tools are correctly categorized."""
    differ = ToolDiffer()
    s1 = [_make_schema("tool_a"), _make_schema("tool_b")]
    s2 = [_make_schema("tool_b"), _make_schema("tool_c")]

    result = differ.diff(s1, s2)
    assert result.has_changes
    assert result.added == ["tool_c"]
    assert result.removed == ["tool_a"]
    assert result.modified == []
    assert result.unchanged == ["tool_b"]


def test_diff_modified() -> None:
    """Verifies AC-006: Schemas with modified definitions are categorized as modified."""
    differ = ToolDiffer()
    s1 = [_make_schema("tool_a", desc="version 1")]
    s2 = [_make_schema("tool_a", desc="version 2")]

    result = differ.diff(s1, s2)
    assert result.has_changes
    assert result.added == []
    assert result.removed == []
    assert result.modified == ["tool_a"]
    assert result.unchanged == []


def test_diff_performance_sla() -> None:
    """Verifies AC-010: Diffing 100 tools runs in under 5.0ms SLA."""
    differ = ToolDiffer()
    s1 = [_make_schema(f"tool_{i}") for i in range(100)]
    s2 = [_make_schema(f"tool_{i}") for i in range(95)] + [_make_schema("tool_new")]

    start = time.perf_counter()
    result = differ.diff(s1, s2)
    elapsed_ms = (time.perf_counter() - start) * 1000.0

    assert result.has_changes
    assert "tool_new" in result.added
    assert elapsed_ms < 5.0, f"Diff took {elapsed_ms:.2f}ms, SLA ceiling is 5.0ms"
