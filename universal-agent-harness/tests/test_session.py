"""Tests for JsonSessionStore atomic JSON file persistence (AC-009)."""

import json

import pytest

from agent_harness.engine.messages import AgentMessage, RoleEnum
from agent_harness.engine.session import JsonSessionStore
from agent_harness.exceptions import SessionPersistenceError


def test_session_store_atomic_save_and_load(tmp_path):
    store = JsonSessionStore(storage_dir=tmp_path)
    session_id = "test_session_123"

    assert not store.exists(session_id)

    messages = [
        AgentMessage(role=RoleEnum.USER, content="Hello"),
        AgentMessage(role=RoleEnum.ASSISTANT, content="Hi there!", tags=["greeting"]),
    ]

    saved_path = store.save(
        session_id=session_id, messages=messages, metadata={"user_id": "u1"}
    )
    assert saved_path.exists()
    assert saved_path.name == f"{session_id}.json"
    assert store.exists(session_id)

    # Inspect raw JSON on disk
    with open(saved_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert data["session_id"] == session_id
    assert data["metadata"] == {"user_id": "u1"}
    assert len(data["messages"]) == 2

    # Load and restore AgentMessages
    loaded_msgs, meta = store.load(session_id)
    assert len(loaded_msgs) == 2
    assert meta == {"user_id": "u1"}
    assert loaded_msgs[0].id == messages[0].id
    assert loaded_msgs[0].role == RoleEnum.USER
    assert loaded_msgs[0].content == "Hello"
    assert loaded_msgs[1].tags == ["greeting"]


def test_session_store_load_nonexistent_raises(tmp_path):
    store = JsonSessionStore(storage_dir=tmp_path)
    with pytest.raises(FileNotFoundError):
        store.load("non_existent_session")


def test_session_store_corrupted_json_raises_session_persistence_error(tmp_path):
    store = JsonSessionStore(storage_dir=tmp_path)
    bad_file = tmp_path / "bad_session.json"
    bad_file.write_text("invalid-json{", encoding="utf-8")

    with pytest.raises(SessionPersistenceError, match="Failed to parse session JSON"):
        store.load("bad_session")


def test_session_store_delete(tmp_path):
    store = JsonSessionStore(storage_dir=tmp_path)
    store.save("sess_del", [AgentMessage(role=RoleEnum.USER, content="bye")])
    assert store.exists("sess_del")

    assert store.delete("sess_del") is True
    assert not store.exists("sess_del")
    assert store.delete("sess_del") is False
