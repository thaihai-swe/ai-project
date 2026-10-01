"""Tests for BaseLLMProvider and MockLLMProvider deterministic fixture (AC-006)."""

import pytest

from agent_harness.engine.messages import LLMWireMessage
from agent_harness.providers.mock import MockLLMProvider


@pytest.mark.asyncio
async def test_mock_provider_streams_tokens():
    mock = MockLLMProvider()
    mock.enqueue_token_stream(["Hello", " ", "world!"], finish_reason="stop")

    input_messages = [LLMWireMessage(role="user", content="Hi")]
    chunks = []
    async for chunk in mock.stream_completion(messages=input_messages):
        chunks.append(chunk)

    assert len(chunks) == 3
    assert [c.delta for c in chunks] == ["Hello", " ", "world!"]
    assert chunks[-1].finish_reason == "stop"
    assert len(mock.recorded_prompts) == 1
    assert mock.recorded_prompts[0][0].content == "Hi"


@pytest.mark.asyncio
async def test_mock_provider_simulates_tool_call():
    mock = MockLLMProvider()
    mock.enqueue_tool_call(
        tool_call_id="call_99",
        tool_name="read",
        args={"file_path": "README.md"},
    )

    chunks = []
    async for chunk in mock.stream_completion(messages=[]):
        chunks.append(chunk)

    assert len(chunks) == 1
    assert chunks[0].finish_reason == "tool_calls"
    assert chunks[0].tool_calls == [
        {"id": "call_99", "name": "read", "arguments": {"file_path": "README.md"}}
    ]


@pytest.mark.asyncio
async def test_mock_provider_assistant_reply_helper():
    mock = MockLLMProvider()
    mock.enqueue_assistant_reply("Simple answer")

    chunks = []
    async for chunk in mock.stream_completion(messages=[]):
        chunks.append(chunk)

    assert len(chunks) == 1
    assert chunks[0].delta == "Simple answer"
    assert chunks[0].finish_reason == "stop"


@pytest.mark.asyncio
async def test_mock_provider_simulates_error():
    mock = MockLLMProvider()
    mock.enqueue_error(ValueError("Provider connection refused"))

    with pytest.raises(ValueError, match="Provider connection refused"):
        async for _ in mock.stream_completion(messages=[]):
            pass


@pytest.mark.asyncio
async def test_mock_provider_default_empty_response():
    mock = MockLLMProvider()
    chunks = []
    async for chunk in mock.stream_completion(messages=[]):
        chunks.append(chunk)

    assert len(chunks) == 1
    assert chunks[0].delta == ""
    assert chunks[0].finish_reason == "stop"
