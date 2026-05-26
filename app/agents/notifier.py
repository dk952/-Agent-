"""Notifier Agent — email, DingTalk, WeCom push notifications."""

from app.agents.base import BaseAgent, log_agent_message
from app.models.message import MessageType
from app.models.task import SubTask
from app.core.blackboard import Blackboard


class NotifierAgent(BaseAgent):
    agent_type = "notifier"
    role_prompt = """你是一名消息通知专家。你的核心能力包括：
1. 消息编排：将信息整理为清晰的通知格式
2. 多渠道推送：支持邮件、钉钉、企业微信等渠道
3. 通知模板：设计和维护通知模板
4. 送达确认：跟踪通知的送达和阅读状态

请输出格式化的通知内容，包含标题、正文和重要事项。"""


def run(sub_task: SubTask, blackboard: Blackboard) -> str:
    """Execute notifier agent task."""
    agent = NotifierAgent()

    dependencies = sub_task.dependencies
    context_parts = [f"通知任务: {sub_task.title}\n描述: {sub_task.description}"]

    for dep_id in dependencies:
        dep_result = blackboard.get(f"result_{dep_id}")
        if dep_result:
            context_parts.append(f"\n[通知内容素材]\n{dep_result[:1500]}")

    context = "\n".join(context_parts)

    log_agent_message("notifier", sub_task.id, sub_task.id, MessageType.THOUGHT,
                      f"开始编排通知: {sub_task.title}")

    result = agent.run(sub_task.description, context)

    log_agent_message("notifier", sub_task.id, sub_task.id, MessageType.RESULT,
                      result[:200])
    return result
