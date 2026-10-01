"""Integration tests for Agent loop with ToolRegistry and MockLLMProvider."""

import pytest

from agent_harness.engine.events import (
    AgentEndEvent,
    AgentStartEvent,
    ToolEndEvent,
)
from agent_harness.engine.loop import Agent
from agent_harness.engine.messages import RoleEnum
from agent_harness.providers.mock import MockLLMProvider
from agent_harness.tools.decorator import tool
from agent_harness.tools.registry import ToolRegistry


@pytest.mark.asyncio
async def test_agent_tool_execution_integration() -> None:
    registry = ToolRegistry()

    @tool(name="calc", description="Performs addition")
    def calc(x: int, y: int) -> int:
        return x + y

    registry.register(calc)

    mock_provider = MockLLMProvider()

    # Turn 1: Assistant calls tool 'calc' with malformed JSON needing repair
    mock_provider.enqueue_tool_call(
        name="calc",
        arguments='```json\n{x: 10, y: 32,}\n```',
        tool_call_id="call_calc_1",
    )

    # Turn 2: Assistant receives tool result and provides final answer
    mock_provider.enqueue_token_stream(
        ["The", " answer", " is", " 42."],
        finish_reason="stop",
    )

    agent = Agent(
        provider=mock_provider,
        tools=registry,
        system_prompt="You are a math assistant.",
    )

    events = []
    async for event in agent.prompt("Add 10 and 32"):
        events.append(event)

    # 1. Verify Event Stream
    assert isinstance(events[0], AgentStartEvent)
    assert events[0].tools_declared == ["calc"]

    event_types = [e.type for e in events]
    assert "tool_preflight" in event_types
    assert "tool_start" in event_types
    assert "tool_end" in event_types
    assert isinstance(events[-1], AgentEndEvent)
    assert events[-1].final_status == "completed"

    tool_end = next(e for e in events if isinstance(e, ToolEndEvent))
    assert tool_end.result == "42"
    assert tool_end.is_error is False

    # 2. Verify History DAG
    roles = [m.role for m in agent.history]
    assert roles == [
        RoleEnum.SYSTEM,
        RoleEnum.USER,
        RoleEnum.ASSISTANT,
        RoleEnum.TOOL,
        RoleEnum.ASSISTANT,
    ]
    tool_msg = agent.history[3]
    assert tool_msg.content == "42"
    assert tool_msg.tool_call_id == "call_calc_1"

    final_msg = agent.history[4]
    assert final_msg.content == "The answer is 42."
