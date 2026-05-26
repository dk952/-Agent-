"""Memory Agent — long-term memory storage, knowledge retrieval."""

from app.agents.base import BaseAgent, log_agent_message
from app.models.message import MessageType
from app.models.task import SubTask
from app.core.blackboard import Blackboard
from app.core.memory import long_term_memory


class MemoryAgent(BaseAgent):
    agent_type = "memory_agent"
    role_prompt = """你是一名知识管理专家。你的核心能力包括：
1. 知识整理：将信息和经验整理为结构化的知识条目
2. 经验总结：从任务执行中提取可复用的经验和教训
3. 知识检索：根据当前需求检索相关的历史知识和经验
4. 知识关联：发现不同知识之间的关联关系

请用中文输出，使用结构化格式。"""


def run(sub_task: SubTask, blackboard: Blackboard) -> str:
    """Execute memory agent task."""
    agent = MemoryAgent()

    context_parts = [f"记忆任务: {sub_task.title}\n描述: {sub_task.description}"]

    # Try to retrieve relevant past knowledge
    if long_term_memory.is_available():
        similar = long_term_memory.search(sub_task.description, n_results=3)
        if similar:
            memories = "\n".join(f"- {m['content'][:300]}" for m in similar)
            context_parts.append(f"\n[相关历史记忆]\n{memories}")

    context = "\n".join(context_parts)

    log_agent_message("memory_agent", sub_task.id, sub_task.id, MessageType.THOUGHT,
                      f"开始记忆处理: {sub_task.title}")

    result = agent.run(sub_task.description, context)

    # Store this experience
    long_term_memory.store(
        f"memory_{sub_task.id}",
        f"[{sub_task.agent_type}] {sub_task.title}: {result[:500]}",
        {"task_id": sub_task.id, "agent_type": "memory_agent"},
    )

    log_agent_message("memory_agent", sub_task.id, sub_task.id, MessageType.RESULT,
                      result[:200])
    return result
