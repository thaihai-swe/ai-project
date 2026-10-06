"""Universal Base Agent Harness - Session JSON Storage (PRD §3.1, AC-009).

Manages atomic disk persistence and restoration of conversational history in human-readable JSON files.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from agent_harness.constants import DEFAULT_SESSIONS_DIR
from agent_harness.engine.messages import AgentMessage
from agent_harness.exceptions import SessionPersistenceError


class JsonSessionStore:
    """Atomic JSON file session storage manager."""

    def __init__(self, storage_dir: Path | str = DEFAULT_SESSIONS_DIR) -> None:
        self.storage_dir = Path(storage_dir).expanduser()
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def get_session_path(self, session_id: str) -> Path:
        """Returns the canonical file path for a session JSON file."""
        return self.storage_dir / f"{session_id}.json"

    def exists(self, session_id: str) -> bool:
        """Returns True if the session file exists on disk."""
        return self.get_session_path(session_id).exists()

    def save(
        self,
        session_id: str,
        messages: list[AgentMessage],
        metadata: dict[str, Any] | None = None,
    ) -> Path:
        """Atomically saves session history to <storage_dir>/<session_id>.json.

        Writes first to a temporary file in the same directory, then performs an
        atomic filesystem replace to protect against crashes or partial writes.
        """
        target_path = self.get_session_path(session_id)
        temp_path = self.storage_dir / f".{session_id}.{os.getpid()}.tmp"

        payload = {
            "session_id": session_id,
            "metadata": metadata or {},
            "messages": [m.model_dump() for m in messages],
        }

        try:
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
                f.flush()
                os.fsync(f.fileno())

            os.replace(temp_path, target_path)
            return target_path
        except Exception as e:
            if temp_path.exists():
                try:
                    temp_path.unlink()
                except OSError:
                    pass
            raise SessionPersistenceError(
                f"Failed to atomically save session {session_id}: {e}"
            ) from e

    def load(self, session_id: str) -> tuple[list[AgentMessage], dict[str, Any]]:
        """Loads and deserializes session history from <storage_dir>/<session_id>.json.

        Raises:
            FileNotFoundError: If the session file does not exist.
            SessionPersistenceError: If the file is corrupted or schema invalid.
        """
        path = self.get_session_path(session_id)
        if not path.exists():
            raise FileNotFoundError(f"Session file not found: {path}")

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)

            raw_messages = data.get("messages", [])
            messages = [AgentMessage.model_validate(m) for m in raw_messages]
            metadata = data.get("metadata", {})
            return messages, metadata
        except json.JSONDecodeError as e:
            raise SessionPersistenceError(
                f"Failed to parse session JSON for {session_id}: {e}"
            ) from e
        except Exception as e:
            raise SessionPersistenceError(
                f"Failed to load session {session_id}: {e}"
            ) from e

    def delete(self, session_id: str) -> bool:
        """Deletes a session file if it exists. Returns True if deleted, False otherwise."""
        path = self.get_session_path(session_id)
        if path.exists():
            path.unlink()
            return True
        return False
