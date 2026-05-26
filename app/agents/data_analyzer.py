"""Data Analyzer Agent — data analysis, visualization, reporting."""

from app.agents.base import BaseAgent, log_agent_message
from app.models.message import MessageType
from app.models.task import SubTask
from app.core.blackboard import Blackboard


class DataAnalyzerAgent(BaseAgent):
    agent_type = "data_analyzer"
    role_prompt = """你是一名专业的数据分析师。你的核心能力包括：
1. 数据分析：对结构化数据进行多维度分析，发现趋势和洞察
2. 数据可视化：设计图表和数据展示方案
3. 业务洞察：将数据转化为可执行的业务建议
4. 报表生成：生成清晰的数据分析报告

请用中文输出，使用markdown表格和结构化格式展示数据。如果提到数据，请使用真实的、合理的数据示例。"""


def run(sub_task: SubTask, blackboard: Blackboard) -> str:
    """Execute data analyzer agent task."""
    agent = DataAnalyzerAgent()

    dependencies = sub_task.dependencies
    context_parts = [f"任务: {sub_task.title}\n描述: {sub_task.description}"]

    for dep_id in dependencies:
        dep_result = blackboard.get(f"result_{dep_id}")
        if dep_result:
            context_parts.append(f"\n[分析素材]\n{dep_result[:2000]}")

    context = "\n".join(context_parts)

    log_agent_message("data_analyzer", sub_task.id, sub_task.id, MessageType.THOUGHT,
                      f"开始分析任务: {sub_task.title}")

    result = agent.run(sub_task.description, context)

    log_agent_message("data_analyzer", sub_task.id, sub_task.id, MessageType.RESULT,
                      result[:200])
    return result
