"""Blackboard — shared context and communication space for all agents.

Each task gets its own Blackboard instance where agents can:
- Read/write shared data (the "blackboard")
- Track agent contributions
- Store intermediate results
"""

from __future__ import annotations
from typing import Any, Optional
from datetime import datetime


class Blackboard:
    """Shared workspace for agents collaborating on a task."""

    def __init__(self, task_id: str):
        self.task_id = task_id
        self._data: dict[str, Any] = {}
        self._agent_contributions: list[dict] = []
        self._task_plan: Optional[str] = None
        self._created_at = datetime.now()

    # --- Shared data access ---

    def set(self, key: str, value: Any):
        self._data[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def update(self, data: dict):
        self._data.update(data)

    @property
    def all_data(self) -> dict:
        return dict(self._data)

    # --- Task plan ---

    def set_task_plan(self, plan: str):
        self._task_plan = plan

    def get_task_plan(self) -> str | None:
        return self._task_plan

    # --- Agent contributions ---

    def record_contribution(self, agent_type: str, action: str, summary: str):
        self._agent_contributions.append({
            "agent_type": agent_type,
            "action": action,
            "summary": summary,
            "timestamp": datetime.now().isoformat(),
        })

    def get_contributions(self, agent_type: str | None = None) -> list[dict]:
        if agent_type:
            return [c for c in self._agent_contributions if c["agent_type"] == agent_type]
        return list(self._agent_contributions)

    def get_full_log(self) -> str:
        """Render full blackboard log as text for LLM context."""
        lines = [f"=== Blackboard: {self.task_id} ==="]
        if self._task_plan:
            lines.append(f"\n[Task Plan]\n{self._task_plan}")
        if self._data:
            lines.append(f"\n[Shared Data]")
            for k, v in self._data.items():
                val_str = str(v)[:500]
                lines.append(f"  {k}: {val_str}")
        if self._agent_contributions:
            lines.append(f"\n[Agent Contributions]")
            for c in self._agent_contributions:
                lines.append(f"  [{c['agent_type']}] {c['action']}: {c['summary'][:200]}")
        return "\n".join(lines)


# Factory for creating blackboards per task
_blackboards: dict[str, Blackboard] = {}


def get_blackboard(task_id: str) -> Blackboard:
    """Get or create a blackboard for a task."""
    if task_id not in _blackboards:
        _blackboards[task_id] = Blackboard(task_id)
    return _blackboards[task_id]


def clear_blackboard(task_id: str):
    _blackboards.pop(task_id, None)
