"""Orchestrator — DAG-based task decomposition and agent scheduling.

The orchestrator:
1. Receives a high-level task
2. Uses LLM to decompose it into a DAG of sub-tasks
3. Schedules and dispatches sub-tasks to appropriate agents
4. Handles dependencies, sequencing, and result merging
5. Supports sequential chains, parallel fan-out, and conditional branches
"""

from __future__ import annotations
from typing import Callable
from datetime import datetime
import json
import re

from app.models.task import Task, SubTask, TaskStatus, TaskPriority, task_store
from app.models.message import Message, MessageType, message_log
from app.core.blackboard import get_blackboard
from app.core.llm import chat_str
from app.core.memory import long_term_memory

# Agent registry: agent_type -> callable(sub_task, blackboard) -> str
AgentFunc = Callable[..., str]
_agent_registry: dict[str, AgentFunc] = {}


def register_agent(agent_type: str, func: AgentFunc):
    _agent_registry[agent_type] = func


def get_agent(agent_type: str) -> AgentFunc | None:
    return _agent_registry.get(agent_type)


def log_message(
    task_id: str,
    sub_task_id: str | None,
    agent_type: str,
    msg_type: MessageType,
    content: str,
    target_agent: str | None = None,
):
    msg = Message(
        task_id=task_id,
        sub_task_id=sub_task_id,
        agent_type=agent_type,
        target_agent=target_agent,
        msg_type=msg_type,
        content=content,
    )
    message_log.add(msg)


def decompose_task(task: Task) -> list[dict]:
    """Use LLM to decompose a high-level task into sub-tasks."""
    log_message(task.id, None, "orchestrator", MessageType.THOUGHT,
                f"Decomposing task: {task.title}")

    prompt = f"""你是一个专业的任务分解专家。请将以下运营任务分解为3-8个具体的子任务。

任务标题: {task.title}
任务描述: {task.description}

可用Agent类型:
- researcher: 信息调研、竞品分析、行业研究
- content: 内容创作、文案撰写、报告生成
- data_analyzer: 数据分析、可视化、报表
- monitor: 系统监控、指标采集
- notifier: 消息通知、邮件推送
- quality_checker: 质量审查、一致性校验
- decision: 方案评估、决策建议
- memory_agent: 记忆存储、知识检索

请以JSON数组格式返回，每个元素包含:
{{
    "title": "子任务标题",
    "description": "子任务描述",
    "agent_type": "负责的Agent类型",
    "dependencies": ["依赖的子任务标题（如无则空数组）"],
    "priority": "high/medium/low"
}}

确保依赖关系合理，子任务按执行顺序排列。只输出JSON，不要其他内容。"""

    try:
        response = chat_str(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
        )
        # Extract JSON from response
        json_match = re.search(r'\[.*\]', response, re.DOTALL)
        if json_match:
            sub_tasks_data = json.loads(json_match.group())
        else:
            sub_tasks_data = json.loads(response)

        log_message(task.id, None, "orchestrator", MessageType.OBSERVATION,
                    f"Decomposed into {len(sub_tasks_data)} sub-tasks")
        return sub_tasks_data
    except Exception as e:
        log_message(task.id, None, "orchestrator", MessageType.ERROR,
                    f"Decomposition failed: {e}")
        # Fallback: create a single sub-task
        return [{
            "title": task.title,
            "description": task.description,
            "agent_type": "content",
            "dependencies": [],
            "priority": "medium",
        }]


def get_ready_sub_tasks(sub_tasks: list[SubTask]) -> list[SubTask]:
    """Get sub-tasks whose dependencies are all completed."""
    completed_titles = {t.title for t in sub_tasks if t.status == TaskStatus.COMPLETED}
    ready = []
    for st in sub_tasks:
        if st.status != TaskStatus.PENDING:
            continue
        if all(dep in completed_titles for dep in st.dependencies):
            ready.append(st)
    return ready


def execute_task(task_id: str) -> str:
    """Execute a task end-to-end through the multi-agent pipeline.

    This is the main entry point for task execution, implementing
    the long-chain reasoning loop.
    """
    task = task_store.get(task_id)
    if not task:
        return f"Task {task_id} not found"

    blackboard = get_blackboard(task_id)
    task.status = TaskStatus.DECOMPOSING
    task_store.update(task)

    # Step 1: Decompose
    sub_tasks_data = decompose_task(task)
    title_to_id = {}

    for std in sub_tasks_data:
        st = SubTask(
            title=std["title"],
            description=std["description"],
            agent_type=std.get("agent_type", "content"),
            dependencies=std.get("dependencies", []),
            priority=TaskPriority(std.get("priority", "medium")),
        )
        task.sub_tasks.append(st)
        title_to_id[st.title] = st.id

    # Re-map dependencies to use IDs
    for st in task.sub_tasks:
        resolved_deps = []
        for dep_title in st.dependencies:
            if dep_title in title_to_id:
                resolved_deps.append(title_to_id[dep_title])
        st.dependencies = resolved_deps

    # Store task plan on blackboard
    plan_str = "\n".join(
        f"{i+1}. [{st.agent_type}] {st.title} (依赖: {st.dependencies})"
        for i, st in enumerate(task.sub_tasks)
    )
    blackboard.set_task_plan(plan_str)
    task_store.update(task)

    # Step 2-4: Execute sub-tasks in DAG order (long-chain reasoning loop)
    task.status = TaskStatus.IN_PROGRESS
    task_store.update(task)

    completed_count = 0
    max_iterations = len(task.sub_tasks) * 3  # Safety limit
    iterations = 0

    while completed_count < len(task.sub_tasks) and iterations < max_iterations:
        iterations += 1
        ready = get_ready_sub_tasks(task.sub_tasks)
        if not ready:
            # Circular dependency or all remaining have unmet deps
            for st in task.sub_tasks:
                if st.status == TaskStatus.PENDING:
                    st.status = TaskStatus.FAILED
                    st.reasoning_log.append("Dependencies cannot be satisfied (possible circular dependency)")
            break

        for sub_task in ready:
            sub_task.status = TaskStatus.IN_PROGRESS
            sub_task.reasoning_log.append(f"Starting execution at {datetime.now().isoformat()}")
            task_store.update(task)

            # Find the agent function
            agent_func = get_agent(sub_task.agent_type)
            if not agent_func:
                result = f"No agent registered for type: {sub_task.agent_type}"
                sub_task.status = TaskStatus.FAILED
                sub_task.result = result
                sub_task.reasoning_log.append(f"FAILED: {result}")
            else:
                try:
                    result = agent_func(sub_task, blackboard)
                    sub_task.result = result
                    sub_task.status = TaskStatus.COMPLETED
                    sub_task.completed_at = datetime.now()
                    sub_task.reasoning_log.append(f"COMPLETED at {sub_task.completed_at.isoformat()}")

                    # Store result on blackboard
                    blackboard.set(f"result_{sub_task.id}", result)
                    blackboard.record_contribution(
                        sub_task.agent_type,
                        f"Completed: {sub_task.title}",
                        result[:200],
                    )

                    # Store in long-term memory
                    long_term_memory.store(
                        f"{task_id}_{sub_task.id}",
                        f"[{sub_task.agent_type}] {sub_task.title}: {result[:500]}",
                        {"task_id": task_id, "agent_type": sub_task.agent_type},
                    )

                except Exception as e:
                    error_msg = f"Agent execution error: {e}"
                    sub_task.status = TaskStatus.FAILED
                    sub_task.result = error_msg
                    sub_task.reasoning_log.append(f"ERROR: {error_msg}")

            task_store.update(task)

        completed_count = sum(1 for t in task.sub_tasks if t.status in (TaskStatus.COMPLETED, TaskStatus.FAILED))

    # Step 5: Synthesize final result
    task.update_status()
    if task.status == TaskStatus.COMPLETED:
        task.final_result = _synthesize_results(task, blackboard)
    else:
        task.final_result = _synthesize_failure_report(task, blackboard)

    task_store.update(task)
    log_message(task.id, None, "orchestrator", MessageType.RESULT,
                f"Task completed with status: {task.status}")
    return task.final_result or task.error or "Task completed with unknown status"


def _synthesize_results(task: Task, blackboard) -> str:
    """Use LLM to synthesize all sub-task results into a final report."""
    parts = [f"# {task.title}\n"]
    parts.append(f"**描述**: {task.description}\n")

    for st in task.sub_tasks:
        if st.status == TaskStatus.COMPLETED and st.result:
            parts.append(f"\n## {st.title}\n")
            parts.append(f"*由 {st.agent_type} 完成*\n")
            parts.append(st.result)

    return "\n".join(parts)


def _synthesize_failure_report(task: Task, blackboard) -> str:
    """Generate a report even when some sub-tasks failed."""
    parts = [f"# {task.title} (部分完成)\n"]
    parts.append(f"**描述**: {task.description}\n")

    for st in task.sub_tasks:
        status_icon = "✅" if st.status == TaskStatus.COMPLETED else "❌"
        parts.append(f"\n## {status_icon} {st.title}\n")
        parts.append(f"*由 {st.agent_type} 执行 — 状态: {st.status.value}*\n")
        if st.result:
            parts.append(st.result)
        if st.reasoning_log:
            parts.append("\n**执行日志:**\n")
            parts.append("\n".join(f"- {log}" for log in st.reasoning_log[-3:]))

    return "\n".join(parts)
