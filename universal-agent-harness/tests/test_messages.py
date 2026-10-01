"""Tests for AgentMessage, LLMWireMessage, and Dual-Message projection (AC-004)."""

from agent_harness.engine.messages import AgentMessage, LLMWireMessage, RoleEnum


def test_role_enum_values():
    assert RoleEnum.SYSTEM.value == "system"
    assert RoleEnum.USER.value == "user"
    assert RoleEnum.ASSISTANT.value == "assistant"
    assert RoleEnum.TOOL_RESULT.value == "tool_result"
    assert RoleEnum.NOTIFICATION.value == "notification"


def test_agent_message_creation_defaults():
    msg = AgentMessage(role=RoleEnum.USER, content="Hello")
    assert msg.role == RoleEnum.USER
    assert msg.content == "Hello"
    assert isinstance(msg.id, str) and len(msg.id) > 0
    assert isinstance(msg.timestamp, float)
    assert msg.tags == []
    assert msg.tool_metadata == {}
    assert msg.tool_calls is None
    assert msg.tool_call_id is None


def test_dual_message_wire_projection_strips_internal_metadata():
    """AC-004: to_wire() must strictly project to LLMWireMessage and strip internal metadata."""
    msg = AgentMessage(
        role=RoleEnum.ASSISTANT,
        content="Thinking complete",
        tool_calls=[
            {"id": "call_1", "name": "read", "arguments": {"file_path": "a.txt"}}
        ],
        tool_metadata={"duration_ms": 120, "exit_code": 0, "disk_offloaded": False},
        tags=["ui:thinking", "perf:fast"],
    )

    wire = msg.to_wire()
    assert isinstance(wire, LLMWireMessage)
    assert wire.role == "assistant"
    assert wire.content == "Thinking complete"
    assert wire.tool_calls == [
        {"id": "call_1", "name": "read", "arguments": {"file_path": "a.txt"}}
    ]
    assert wire.tool_call_id is None

    # Verify internal fields are NOT present on wire schema
    wire_dict = wire.model_dump()
    assert "tool_metadata" not in wire_dict
    assert "tags" not in wire_dict
    assert "id" not in wire_dict
    assert "timestamp" not in wire_dict


def test_tool_result_wire_projection():
    """AC-004: tool_result role converts cleanly to standard wire role."""
    msg = AgentMessage(
        role=RoleEnum.TOOL_RESULT,
        content="File content: hello",
        tool_call_id="call_1",
        tool_metadata={"bytes": 19},
    )

    wire = msg.to_wire()
    assert wire.role == "tool"
    assert wire.content == "File content: hello"
    assert wire.tool_call_id == "call_1"


def test_agent_message_serialization_roundtrip():
    msg = AgentMessage(
        role=RoleEnum.USER,
        content="Test content",
        tags=["initial"],
        tool_metadata={"client": "test"},
    )
    data = msg.model_dump()
    restored = AgentMessage.model_validate(data)
    assert restored.id == msg.id
    assert restored.role == msg.role
    assert restored.content == msg.content
    assert restored.tags == msg.tags
    assert restored.tool_metadata == msg.tool_metadata
