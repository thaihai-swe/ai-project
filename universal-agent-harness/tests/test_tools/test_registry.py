"""Tests for ToolRegistry and concurrency barrier."""

import asyncio
import time

import pytest

from agent_harness.exceptions.tool import ToolError
from agent_harness.tools.decorator import tool
from agent_harness.tools.registry import ToolRegistry


@pytest.mark.asyncio
async def test_registry_registration() -> None:
    registry = ToolRegistry()

    @tool(name="read_file", description="Reads file content")
    def read_file(path: str) -> str:
        return f"content of {path}"

    registry.register(read_file)
    assert registry.has_tool("read_file")
    assert registry.get("read_file") is read_file

    # Duplicate name rejection
    with pytest.raises(ValueError, match="already registered"):
        registry.register(read_file)

    # Missing tool lookup
    with pytest.raises(ToolError, match="not found"):
        registry.get("non_existent")

    # Schema export
    schemas = registry.list_schemas()
    assert len(schemas) == 1
    assert schemas[0]["function"]["name"] == "read_file"


@pytest.mark.asyncio
async def test_json_healing_during_dispatch() -> None:
    registry = ToolRegistry()

    @tool(name="greet", description="Greets a person")
    def greet(name: str, shout: bool = False) -> str:
        msg = f"Hello, {name}!"
        return msg.upper() if shout else msg

    registry.register(greet)

    # Malformed argument with markdown fences, trailing comma, unquoted key
    raw_args = '```json\n{name: "Alice", shout: true,}\n```'
    result = await registry.execute_call(
        tool_call_id="call_99",
        name="greet",
        raw_args=raw_args,
    )

    assert not result.is_error
    assert result.result == "HELLO, ALICE!"
    assert result.tool_call_id == "call_99"


@pytest.mark.asyncio
async def test_concurrency_barrier() -> None:
    registry = ToolRegistry()

    execution_order: list[str] = []

    @tool(name="async_read", is_mutating=False)
    async def async_read(tag: str, delay: float = 0.05) -> str:
        await asyncio.sleep(delay)
        execution_order.append(f"read_{tag}")
        return f"read_{tag}_done"

    @tool(name="async_write", is_mutating=True)
    async def async_write(tag: str, delay: float = 0.05) -> str:
        await asyncio.sleep(delay)
        execution_order.append(f"write_{tag}")
        return f"write_{tag}_done"

    registry.register(async_read)
    registry.register(async_write)

    # 1. Non-mutating calls execute in parallel
    read_calls = [
        {"id": "r1", "name": "async_read", "arguments": {"tag": "1", "delay": 0.05}},
        {"id": "r2", "name": "async_read", "arguments": {"tag": "2", "delay": 0.05}},
        {"id": "r3", "name": "async_read", "arguments": {"tag": "3", "delay": 0.05}},
    ]

    start_parallel = time.perf_counter()
    read_results = await registry.execute_calls(read_calls)
    parallel_duration = time.perf_counter() - start_parallel

    assert len(read_results) == 3
    assert all(not r.is_error for r in read_results)
    # 3 x 0.05s executed concurrently should take ~0.05-0.08s, well under 0.12s
    assert parallel_duration < 0.12, f"Parallel reads took {parallel_duration:.3f}s (expected < 0.12s)"

    # 2. Mutating calls enforce serial execution barrier
    write_calls = [
        {"id": "w1", "name": "async_write", "arguments": {"tag": "A", "delay": 0.04}},
        {"id": "w2", "name": "async_write", "arguments": {"tag": "B", "delay": 0.04}},
        {"id": "w3", "name": "async_write", "arguments": {"tag": "C", "delay": 0.04}},
    ]

    start_serial = time.perf_counter()
    write_results = await registry.execute_calls(write_calls)
    serial_duration = time.perf_counter() - start_serial

    assert len(write_results) == 3
    assert all(not r.is_error for r in write_results)
    # 3 x 0.04s executed serially must take >= 0.11s
    assert serial_duration >= 0.11, f"Serial writes took {serial_duration:.3f}s (expected >= 0.11s)"
