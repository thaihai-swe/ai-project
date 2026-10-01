"""Tests for typed AgentEvent discriminated union across 11 PRD lifecycle types (AC-001, AC-002)."""

import pytest
from pydantic import TypeAdapter, ValidationError

from agent_harness.engine.events import (
    AgentEndEvent,
    AgentEvent,
    AgentStartEvent,
    MessageEndEvent,
    MessageStartEvent,
    TokenEvent,
    ToolEndEvent,
    ToolPreflightEvent,
    ToolStartEvent,
    ToolUpdateEvent,
    TurnEndEvent,
    TurnStartEvent,
)


def test_agent_event_adapter_resolves_all_11_types():
    adapter = TypeAdapter(AgentEvent)

    events_data = [
        {
            "type": "agent_start",
            "session_id": "sess_1",
            "model": "mock-model",
            "tools_declared": ["read", "bash"],
        },
        {"type": "turn_start", "turn_index": 0, "timestamp": 1234567.8},
        {"type": "message_start", "role": "assistant"},
        {"type": "token", "delta": "Hello"},
        {"type": "message_end", "full_content": "Hello world", "finish_reason": "stop"},
        {
            "type": "tool_preflight",
            "tool_call_id": "c1",
            "tool_name": "bash",
            "args": {"cmd": "ls"},
            "requires_approval": True,
        },
        {
            "type": "tool_start",
            "tool_call_id": "c1",
            "tool_name": "bash",
            "timestamp": 1234568.0,
        },
        {"type": "tool_update", "tool_call_id": "c1", "partial_output": "file1.txt\n"},
        {
            "type": "tool_end",
            "tool_call_id": "c1",
            "result": "file1.txt\n",
            "is_error": False,
            "duration_ms": 15,
        },
        {
            "type": "turn_end",
            "turn_index": 0,
            "token_usage": {"input": 100, "output": 20},
        },
        {"type": "agent_end", "final_status": "completed"},
    ]

    expected_classes = [
        AgentStartEvent,
        TurnStartEvent,
        MessageStartEvent,
        TokenEvent,
        MessageEndEvent,
        ToolPreflightEvent,
        ToolStartEvent,
        ToolUpdateEvent,
        ToolEndEvent,
        TurnEndEvent,
        AgentEndEvent,
    ]

    for data, cls in zip(events_data, expected_classes):
        parsed = adapter.validate_python(data)
        assert isinstance(parsed, cls)
        assert parsed.type == data["type"]


def test_invalid_event_type_raises_validation_error():
    adapter = TypeAdapter(AgentEvent)
    with pytest.raises(ValidationError):
        adapter.validate_python({"type": "non_existent_event"})


def test_agent_end_event_statuses():
    for status in ("completed", "cancelled", "error", "turn_limit_reached"):
        ev = AgentEndEvent(final_status=status)
        assert ev.final_status == status

    with pytest.raises(ValidationError):
        AgentEndEvent(final_status="invalid_status")


def test_token_event_attributes():
    ev = TokenEvent(delta="stream chunk")
    assert ev.type == "token"
    assert ev.delta == "stream chunk"
    d = ev.model_dump()
    assert d == {"type": "token", "delta": "stream chunk"}
