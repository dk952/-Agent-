"""Content Agent — copywriting, report generation, translation."""

from app.agents.base import BaseAgent, log_agent_message
from app.models.message import MessageType
from app.models.task import SubTask
from app.core.blackboard import Blackboard


class ContentAgent(BaseAgent):
    agent_type = "content"
    role_prompt = """你是一名专业的内容创作专家。你的核心能力包括：
1. 文案撰写：撰写高质量的中文营销文案、产品描述、品牌故事
2. 报告生成：将数据和信息整理为结构化的专业报告
3. 内容优化：根据目标受众调整语气、风格和表达方式
4. 多语言翻译：中英文互译，保持语义准确和语言流畅

请用中文输出，确保内容专业、清晰、有说服力。"""


def run(sub_task: SubTask, blackboard: Blackboard) -> str:
    """Execute content agent task."""
    agent = ContentAgent()

    dependencies = sub_task.dependencies
    context_parts = [f"任务: {sub_task.title}\n描述: {sub_task.description}"]

    for dep_id in dependencies:
        dep_result = blackboard.get(f"result_{dep_id}")
        if dep_result:
            context_parts.append(f"\n[参考材料]\n{dep_result[:2000]}")

    context = "\n".join(context_parts)

    log_agent_message("content", sub_task.id, sub_task.id, MessageType.THOUGHT,
                      f"开始创作任务: {sub_task.title}")

    result = agent.run(sub_task.description, context)

    log_agent_message("content", sub_task.id, sub_task.id, MessageType.RESULT,
                      result[:200])
    return result
