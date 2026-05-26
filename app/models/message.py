"""Message models for inter-agent communication."""

from __future__ import annotations
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum
from typing import Optional
import uuid


class MessageType(str, Enum):
    THOUGHT = "thought"           # Agent thinking process
    ACTION = "action"             # Agent taking action
    OBSERVATION = "observation"   # Result of an action
    RESULT = "result"             # Final output
    ERROR = "error"               # Error message
    REQUEST = "request"           # Request to another agent
    RESPONSE = "response"         # Response from another agent
    SYSTEM = "system"             # System-level message


class Message(BaseModel):
    """A message in the agent communication system."""
    id: str = Field(default_factory=lambda: uuid.uuid4().hex[:8])
    task_id: str
    sub_task_id: Optional[str] = None
    agent_type: str
    target_agent: Optional[str] = None
    msg_type: MessageType = MessageType.THOUGHT
    content: str
    metadata: dict = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.now)


class MessageLog:
    """Thread-safe message log for a task session."""

    def __init__(self):
        self._messages: list[Message] = []

    def add(self, msg: Message):
        self._messages.append(msg)

    def get_by_task(self, task_id: str) -> list[Message]:
        return [m for m in self._messages if m.task_id == task_id]

    def get_by_agent(self, agent_type: str) -> list[Message]:
        return [m for m in self._messages if m.agent_type == agent_type]

    def get_all(self) -> list[Message]:
        return list(self._messages)

    def clear(self):
        self._messages.clear()


# Global message log
message_log = MessageLog()
