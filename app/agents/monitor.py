"""Monitor Agent — system metrics, anomaly detection, alerting."""

from app.agents.base import BaseAgent, log_agent_message
from app.models.message import MessageType
from app.models.task import SubTask
from app.core.blackboard import Blackboard


class MonitorAgent(BaseAgent):
    agent_type = "monitor"
    role_prompt = """你是一名系统监控专家。你的核心能力包括：
1. 指标监控：定义和跟踪关键业务指标 (KPI)
2. 异常检测：识别数据异常和潜在问题
3. 趋势分析：分析指标变化趋势并预测未来走向
4. 告警建议：基于监控数据给出告警阈值和建议

请用中文输出，使用表格展示指标数据。"""


def run(sub_task: SubTask, blackboard: Blackboard) -> str:
    """Execute monitor agent task."""
    agent = MonitorAgent()

    dependencies = sub_task.dependencies
    context_parts = [f"监控任务: {sub_task.title}\n描述: {sub_task.description}"]

    for dep_id in dependencies:
        dep_result = blackboard.get(f"result_{dep_id}")
        if dep_result:
            context_parts.append(f"\n[参考数据]\n{dep_result[:1000]}")

    context = "\n".join(context_parts)

    log_agent_message("monitor", sub_task.id, sub_task.id, MessageType.THOUGHT,
                      f"开始监控分析: {sub_task.title}")

    result = agent.run(sub_task.description, context)

    log_agent_message("monitor", sub_task.id, sub_task.id, MessageType.RESULT,
                      result[:200])
    return result
