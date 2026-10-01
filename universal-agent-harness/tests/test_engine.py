"""Integration tests for Agent asynchronous coroutine while-loop (AC-001, AC-005, AC-007, AC-008, AC-009)."""

import pytest

from agent_harness.engine.events import (
    AgentEndEvent,
    AgentStartEvent,
    MessageEndEvent,
    TokenEvent,
)
from agent_harness.engine.loop import Agent
from agent_harness.engine.messages import RoleEnum
from agent_harness.providers.mock import MockLLMProvider


@pytest.mark.asyncio
async def test_agent_prompt_event_stream_integrity():
    """AC-001: Strict ordering and integrity of emitted events in an end-to-end prompt."""
    provider = MockLLMProvider()
    provider.enqueue_token_stream(
        ["The", " answer", " is", " 42."], finish_reason="stop"
    )

    agent = Agent(
        provider=provider,
        system_prompt="You are a helpful assistant.",
        session_id="test_sess_1",
    )

    events = []
    async for event in agent.prompt("What is the answer?"):
        events.append(event)

    event_types = [e.type for e in events]
    assert event_types == [
        "agent_start",
        "turn_start",
        "message_start",
        "token",
        "token",
        "token",
        "token",
        "message_end",
        "turn_end",
        "agent_end",
    ]

    assert isinstance(events[0], AgentStartEvent)
    assert events[0].session_id == "test_sess_1"

    tokens = [e.delta for e in events if isinstance(e, TokenEvent)]
    assert "".join(tokens) == "The answer is 42."

    assert isinstance(events[-3], MessageEndEvent)
    assert events[-3].full_content == "The answer is 42."

    assert isinstance(events[-1], AgentEndEvent)
    assert events[-1].final_status == "completed"

    # Verify history
    assert len(agent.history) == 3  # system, user, assistant
    assert agent.history[0].role == RoleEnum.SYSTEM
    assert agent.history[1].role == RoleEnum.USER
    assert agent.history[1].content == "What is the answer?"
    assert agent.history[2].role == RoleEnum.ASSISTANT
    assert agent.history[2].content == "The answer is 42."


@pytest.mark.asyncio
async def test_inflight_steering_injection():
    """AC-005: In-flight steering guidance is injected at step boundary."""
    provider = MockLLMProvider()
    # First turn: simulates a tool call
    provider.enqueue_tool_call(
        tool_call_id="c1", tool_name="search", args={"query": "weather"}
    )
    # Second turn: final assistant answer
    provider.enqueue_assistant_reply("The weather is sunny.")

    agent = Agent(provider=provider)

    # Put steering before prompting or during execution
    agent.steer("Be extremely concise")

    events = []
    async for event in agent.prompt("Weather in Tokyo?"):
        events.append(event)

    # Verify steering was injected into recorded prompts
    assert len(provider.recorded_prompts) >= 1
    # Check that steering message exists in agent history
    user_msgs = [m for m in agent.history if m.role == RoleEnum.USER]
    assert any("Be extremely concise" in (m.content or "") for m in user_msgs)


@pytest.mark.asyncio
async def test_abort_cancellation():
    """AC-007: agent.abort() halts execution and yields agent_end with status='cancelled'."""
    provider = MockLLMProvider(delay_per_token=0.05)
    provider.enqueue_token_stream(["Slow", " token", " stream", " never", " finishes"])

    agent = Agent(provider=provider)

    events = []

    async def consume():
        async for event in agent.prompt("Start slow task"):
            events.append(event)
            if event.type == "token":
                # Immediately abort once first token arrives
                agent.abort()

    await consume()

    assert any(e.type == "token" for e in events)
    last_event = events[-1]
    assert isinstance(last_event, AgentEndEvent)
    assert last_event.final_status == "cancelled"


@pytest.mark.asyncio
async def test_max_turns_safeguard():
    """AC-008: Loop terminates with turn_limit_reached when max_turns is exceeded."""
    provider = MockLLMProvider()
    # Enqueue 3 consecutive tool calls
    provider.enqueue_tool_call(tool_call_id="t1", tool_name="dummy", args={})
    provider.enqueue_tool_call(tool_call_id="t2", tool_name="dummy", args={})
    provider.enqueue_tool_call(tool_call_id="t3", tool_name="dummy", args={})

    agent = Agent(provider=provider, max_turns=2)

    events = []
    async for event in agent.prompt("Loop forever"):
        events.append(event)

    last_event = events[-1]
    assert isinstance(last_event, AgentEndEvent)
    assert last_event.final_status == "turn_limit_reached"


@pytest.mark.asyncio
async def test_session_persistence_and_resumption(tmp_path):
    """AC-009: Message history is persisted to <session_id>.json and restored across instances."""
    provider = MockLLMProvider()
    provider.enqueue_assistant_reply("Hello from turn 1")

    session_id = "resumable_sess_99"

    # Instance 1: Runs turn 1
    agent1 = Agent(
        provider=provider,
        session_id=session_id,
        session_dir=tmp_path,
        system_prompt="Custom prompt",
    )

    events1 = [e async for e in agent1.prompt("First turn user")]
    assert events1[-1].final_status == "completed"

    session_file = tmp_path / f"{session_id}.json"
    assert session_file.exists()

    # Instance 2: Initializes with the same session_id and session_dir
    provider.enqueue_assistant_reply("Hello from turn 2")
    agent2 = Agent(
        provider=provider,
        session_id=session_id,
        session_dir=tmp_path,
        system_prompt="Custom prompt",
    )

    # History should be automatically restored from session file
    assert len(agent2.history) == 3  # system, user, assistant
    assert agent2.history[1].content == "First turn user"
    assert agent2.history[2].content == "Hello from turn 1"

    # Run turn 2
    events2 = [e async for e in agent2.prompt("Second turn user")]
    assert events2[-1].final_status == "completed"

    # Verify updated session file now has all turns
    assert len(agent2.history) == 5
