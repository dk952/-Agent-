"""Quality Checker Agent — content review, consistency validation, format checking."""

from app.agents.base import BaseAgent, log_agent_message
from app.models.message import MessageType
from app.models.task import SubTask
from app.core.blackboard import Blackboard


class QualityCheckerAgent(BaseAgent):
    agent_type = "quality_checker"
    role_prompt = """你是一名专业的质量审核专家。你的核心能力包括：
1. 内容审核：检查内容的准确性、完整性和一致性
2. 质量标准：确保输出符合专业标准和要求
3. 改进建议：对不符合要求的内容给出具体的改进建议
4. 合规检查：确保内容符合相关规范和法律法规

请在审核后给出: 1) 总体评价 2) 发现的问题 3) 改进建议 4) 是否通过"""


def run(sub_task: SubTask, blackboard: Blackboard) -> str:
    """Execute quality checker agent task."""
    agent = QualityCheckerAgent()

    dependencies = sub_task.dependencies
    context_parts = [f"审核任务: {sub_task.title}\n描述: {sub_task.description}"]

    for dep_id in dependencies:
        dep_result = blackboard.get(f"result_{dep_id}")
        if dep_result:
            context_parts.append(f"\n[待审核内容]\n{dep_result}")

    context = "\n".join(context_parts)

    log_agent_message("quality_checker", sub_task.id, sub_task.id, MessageType.THOUGHT,
                      f"开始审核: {sub_task.title}")

    result = agent.run(sub_task.description, context)

    log_agent_message("quality_checker", sub_task.id, sub_task.id, MessageType.RESULT,
                      result[:200])
    return result
