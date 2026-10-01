"""Tests for JSONRepairEngine multi-strategy healing pipeline."""

import json
import time

import pytest

from agent_harness.tools.repair import JSONRepairEngine


def test_passthrough_dict() -> None:
    data = {"path": "test.py", "count": 5}
    assert JSONRepairEngine.repair(data) == data


def test_markdown_fence_repair() -> None:
    raw = '```json\n{"path": "src/app.py", "limit": 20}\n```'
    repaired = JSONRepairEngine.repair(raw)
    assert repaired == {"path": "src/app.py", "limit": 20}

    raw_bare = '```\n{"path": "src/app.py"}\n```'
    assert JSONRepairEngine.repair(raw_bare) == {"path": "src/app.py"}


def test_syntax_normalization() -> None:
    # Trailing commas in objects and arrays
    raw_trailing = '{"items": [1, 2, 3,], "status": "ok",}'
    repaired = JSONRepairEngine.repair(raw_trailing)
    assert repaired == {"items": [1, 2, 3], "status": "ok"}

    # Unquoted keys
    raw_unquoted = '{name: "agent", version: 2, enabled: true}'
    repaired_keys = JSONRepairEngine.repair(raw_unquoted)
    assert repaired_keys == {"name": "agent", "version": 2, "enabled": True}


def test_single_quoted_dict() -> None:
    raw_single = "{'command': 'ls -la', 'timeout': 30}"
    repaired = JSONRepairEngine.repair(raw_single)
    assert repaired == {"command": "ls -la", "timeout": 30}


def test_truncated_stream_closure() -> None:
    # Truncated nested array and object
    raw_truncated = '{"users": [{"id": 1, "name": "Alice"}, {"id": 2'
    repaired = JSONRepairEngine.repair(raw_truncated)
    assert "users" in repaired
    assert len(repaired["users"]) >= 1
    assert repaired["users"][0]["id"] == 1


def test_unrecoverable_json_raises() -> None:
    with pytest.raises(json.JSONDecodeError):
        JSONRepairEngine.repair("this is completely invalid non-json text")


def test_sub_millisecond_repair_overhead() -> None:
    sample_payload = '```json\n{command: "git status", is_staged: true,}\n```'

    # Warmup
    for _ in range(50):
        JSONRepairEngine.repair(sample_payload)

    iterations = 500
    start = time.perf_counter()
    for _ in range(iterations):
        JSONRepairEngine.repair(sample_payload)
    elapsed_ms = (time.perf_counter() - start) * 1000
    avg_latency_ms = elapsed_ms / iterations

    print(f"\nMean JSON Repair latency: {avg_latency_ms:.4f} ms")
    assert avg_latency_ms < 1.0, f"Repair latency {avg_latency_ms:.4f}ms exceeded 1.0ms SLA"
