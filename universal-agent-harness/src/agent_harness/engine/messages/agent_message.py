"""AgentMessage rich domain model."""

import time
import uuid
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from agent_harness.engine.messages.role import RoleEnum
from agent_harness.engine.messages.wire import LLMWireMessage


class AgentMessage(BaseModel):
    """Rich internal representation of a conversational turn or tool execution."""

    model_config = ConfigDict(extra="allow")

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    role: RoleEnum
    content: str | None = None
    tool_calls: list[dict[str, Any]] | None = None
    tool_call_id: str | None = None
    tool_metadata: dict[str, Any] = Field(default_factory=dict)
    tags: list[str] = Field(default_factory=list)
    timestamp: float = Field(default_factory=time.time)

    def to_wire(self) -> LLMWireMessage:
        """Projects internal AgentMessage to a clean vendor-safe LLMWireMessage."""
        if self.role in (RoleEnum.TOOL, RoleEnum.TOOL_RESULT):
            wire_role = "tool"
        else:
            wire_role = self.role.value

        return LLMWireMessage(
            role=wire_role,
            content=self.content,
            tool_calls=self.tool_calls,
            tool_call_id=self.tool_call_id,
        )
