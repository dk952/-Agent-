"""Decision Agent —方案评估、风险分析、决策建议."""

from app.agents.base import BaseAgent, log_agent_message
from app.models.message import MessageType
from app.models.task import SubTask
from app.core.blackboard import Blackboard


class DecisionAgent(BaseAgent):
    agent_type = "decision"
    role_prompt = """你是一名资深的商业决策顾问。你的核心能力包括：
1. 方案评估：从多个维度评估不同方案的优劣
2. 风险分析：识别潜在风险并提出缓解措施
3. 成本收益分析：量化分析投入产出比
4. 决策建议：基于分析给出明确的建议和行动方案

请使用结构化分析框架，输出格式为：
- 方案概述
- 评估维度（可行性、成本、风险、收益等）
- 综合评分
- 最终建议"""


def run(sub_task: SubTask, blackboard: Blackboard) -> str:
    """Execute decision agent task."""
    agent = DecisionAgent()

    dependencies = sub_task.dependencies
    context_parts = [f"决策任务: {sub_task.title}\n描述: {sub_task.description}"]

    for dep_id in dependencies:
        dep_result = blackboard.get(f"result_{dep_id}")
        if dep_result:
            context_parts.append(f"\n[参考分析]\n{dep_result[:2000]}")

    context = "\n".join(context_parts)

    log_agent_message("decision", sub_task.id, sub_task.id, MessageType.THOUGHT,
                      f"开始决策分析: {sub_task.title}")

    result = agent.run(sub_task.description, context)

    log_agent_message("decision", sub_task.id, sub_task.id, MessageType.RESULT,
                      result[:200])
    return result
