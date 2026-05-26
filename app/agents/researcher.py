"""Researcher Agent — information retrieval, competitive analysis, industry research."""

from app.agents.base import BaseAgent, log_agent_message
from app.core.llm import chat_str
from app.models.message import MessageType
from app.models.task import SubTask
from app.core.blackboard import Blackboard


class ResearcherAgent(BaseAgent):
    agent_type = "researcher"
    role_prompt = """你是一名专业的行业研究员。你的核心能力包括：
1. 信息检索与分析：从多个维度收集和整理信息
2. 竞品分析：分析竞争对手的产品、策略和市场定位
3. 行业研究：洞察行业趋势、市场规模和发展方向
4. 数据整合：将碎片化信息整合为结构化报告

请用中文输出，使用清晰的结构化格式。"""


def run(sub_task: SubTask, blackboard: Blackboard) -> str:
    """Execute researcher agent task."""
    agent = ResearcherAgent()

    # Gather context from blackboard
    dependencies = sub_task.dependencies
    context_parts = [f"任务: {sub_task.title}\n描述: {sub_task.description}"]

    for dep_id in dependencies:
        dep_result = blackboard.get(f"result_{dep_id}")
        if dep_result:
            context_parts.append(f"\n[前置任务结果]\n{dep_result[:1000]}")

    context = "\n".join(context_parts)

    log_agent_message("researcher", sub_task.id, sub_task.id, MessageType.THOUGHT,
                      f"开始调研任务: {sub_task.title}")

    result = agent.run(sub_task.description, context)

    log_agent_message("researcher", sub_task.id, sub_task.id, MessageType.RESULT,
                      result[:200])
    return result
