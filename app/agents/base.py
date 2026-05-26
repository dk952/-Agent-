"""Base Agent — defines the think-act-observe cycle for all agents."""

from __future__ import annotations
from typing import Optional
from app.core.llm import chat_str
from app.core.memory import ShortTermMemory
from app.models.message import Message, MessageType, message_log


class BaseAgent:
    """Abstract base agent implementing the think-act-observe cycle.

    Each agent has:
    - A role prompt defining its persona and expertise
    - Short-term memory for current task context
    - Tools for interacting with external systems
    """

    agent_type: str = "base"
    role_prompt: str = "You are a helpful AI agent."

    def __init__(self):
        self.memory = ShortTermMemory(max_size=20)

    def think(self, context: str) -> str:
        """Think step: analyze the task and plan approach."""
        prompt = f"""{self.role_prompt}

当前任务上下文:
{context}

请分析任务并给出你的执行思路。"""
        response = chat_str(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
        )
        self.memory.add("thought", response)
        return response

    def act(self, context: str, instruction: str) -> str:
        """Act step: execute based on the plan."""
        prompt = f"""{self.role_prompt}

上下文:
{context}

执行指令:
{instruction}

请执行上述指令并输出结果。"""
        response = chat_str(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        )
        self.memory.add("action", response)
        return response

    def observe(self, feedback: str) -> str:
        """Observe step: reflect on the result and refine if needed."""
        prompt = f"""{self.role_prompt}

你得到了以下反馈:
{feedback}

请分析这个结果的质量，如有必要提出改进建议。如果结果已经满意，请回复"结果满意"。"""
        response = chat_str(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
        )
        self.memory.add("observation", response)
        return response

    def run(self, task_description: str, context: str = "") -> str:
        """Full think-act-observe cycle."""
        # Think
        thought = self.think(f"{context}\n\n任务: {task_description}")
        # Act
        result = self.act(context, task_description)
        # Observe
        observation = self.observe(result[:500])

        if "结果满意" in observation:
            return result
        else:
            # One refinement cycle
            refined = self.act(
                f"原始任务: {task_description}\n\n之前的输出:\n{result}\n\n改进建议:\n{observation}",
                "请根据改进建议优化上述输出",
            )
            return refined


def log_agent_message(agent_type: str, task_id: str, sub_task_id: str, msg_type: MessageType, content: str):
    """Helper to log agent messages."""
    msg = Message(
        task_id=task_id,
        sub_task_id=sub_task_id,
        agent_type=agent_type,
        msg_type=msg_type,
        content=content,
    )
    message_log.add(msg)
