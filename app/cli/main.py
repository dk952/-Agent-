"""CLI interface for multi-agent-ops using Typer + Rich."""

from __future__ import annotations
import sys
from pathlib import Path
from typing import Optional
import time

import typer
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.table import Table
from rich.live import Live
from rich.spinner import Spinner
from rich.tree import Tree
from rich import box

# Ensure app is importable
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.models.task import Task, TaskStatus, task_store
from app.models.message import MessageType, message_log
from app.core.orchestrator import execute_task
from app.agents.registry import register_all

app = typer.Typer(
    name="multi-agent-ops",
    help="多Agent协同运营自动化系统",
    add_completion=False,
)

# Windows GBK-safe console
import platform
_IS_WINDOWS = platform.system() == "Windows"

# Emoji-to-text mapping for Windows GBK terminal compatibility
_E = {
    "new": "[NEW]", "brain": "[BRAIN]", "ok": "[OK]", "fail": "[FAIL]",
    "wait": "[WAIT]", "search": "[SEARCH]", "write": "[WRITE]",
    "chart": "[CHART]", "target": "[TARGET]", "robot": "[ROBOT]",
    "launch": "[LAUNCH]", "idea": "[IDEA]", "check": "[CHECK]",
}

def emoji(name: str) -> str:
    """Return emoji or text fallback based on platform."""
    fallback = _E.get(name, f"[{name}]")
    return fallback if _IS_WINDOWS else {
        "new": "📋", "brain": "🧠", "ok": "✅", "fail": "❌",
        "wait": "⏳", "search": "🔍", "write": "✍️", "chart": "📊",
        "target": "🎯", "robot": "🤖", "launch": "🚀", "idea": "💡",
        "check": "✅",
    }.get(name, f"[{name}]")

console = Console(force_terminal=not _IS_WINDOWS)

# Register all agents on import
register_all()


@app.command()
def run(
    task: str = typer.Argument(..., help="运营任务描述"),
    title: str = typer.Option(None, "--title", "-t", help="任务标题（可选）"),
    priority: str = typer.Option("medium", "--priority", "-p", help="优先级: low/medium/high"),
):
    """提交一个运营任务并等待执行结果。"""
    task_obj = Task(
        title=title or task[:50],
        description=task,
        priority=priority,  # type: ignore
    )
    task_store.add(task_obj)

    console.print(Panel(f"[bold]{emoji('new')} 新任务[/bold]", expand=False))
    console.print(f"  标题: {task_obj.title}")
    console.print(f"  描述: {task_obj.description}")
    console.print(f"  优先级: {priority}")
    console.print()

    with console.status(f"[bold green]{emoji('brain')} Orchestrator 正在分解任务...", spinner="dots"):
        # Execute
        result = execute_task(task_obj.id)

    # Show results
    task_obj = task_store.get(task_obj.id)

    if task_obj.status == TaskStatus.COMPLETED:
        console.print(Panel(f"[bold green]{emoji('ok')} 任务完成[/bold green]", expand=False))
    else:
        console.print(Panel(f"[bold red]{emoji('fail')} 任务部分完成/失败[/bold red]", expand=False))

    # Show sub-task summary
    table = Table(title="子任务执行情况", box=box.ROUNDED)
    table.add_column("Agent", style="cyan")
    table.add_column("子任务", style="white")
    table.add_column("状态", style="green")

    for st in task_obj.sub_tasks:
        status_icon = emoji("ok") if st.status == TaskStatus.COMPLETED else emoji("fail") if st.status == TaskStatus.FAILED else emoji("wait")
        table.add_row(st.agent_type, st.title, f"{status_icon} {st.status.value}")
    console.print(table)
    console.print()

    # Show full result
    if task_obj.final_result:
        console.print(Panel(Markdown(task_obj.final_result), title="最终结果", border_style="green"))
    else:
        console.print(Panel(task_obj.error or "无输出", title="错误信息", border_style="red"))


@app.command()
def plan(
    task: str = typer.Argument(..., help="运营任务描述"),
    title: str = typer.Option(None, "--title", "-t", help="任务标题"),
):
    """仅展示任务分解计划，不执行。"""
    from app.core.orchestrator import decompose_task
    from app.models.task import Task

    register_all()
    task_obj = Task(title=title or task[:50], description=task)
    task_store.add(task_obj)

    with console.status(f"[bold green]{emoji('brain')} Orchestrator 正在分解任务...", spinner="dots"):
        sub_tasks_data = decompose_task(task_obj)

    tree = Tree(f"[bold]{emoji('new')} 任务分解计划: {task_obj.title}[/bold]")
    for i, std in enumerate(sub_tasks_data, 1):
        agent_type = std.get("agent_type", "?")
        deps = std.get("dependencies", [])
        dep_str = f" (依赖: {', '.join(deps)})" if deps else ""
        branch = tree.add(f"[cyan]{i}. [{agent_type}][/cyan] {std['title']}{dep_str}")
        branch.add(f"[dim]{std['description'][:100]}[/dim]")

    console.print(tree)


@app.command()
def list():
    """列出所有任务。"""
    tasks = task_store.list_all()
    if not tasks:
        console.print("[yellow]暂无任务[/yellow]")
        return

    table = Table(box=box.ROUNDED)
    table.add_column("ID", style="cyan")
    table.add_column("标题", style="white")
    table.add_column("状态", style="green")
    table.add_column("子任务", justify="right")
    table.add_column("创建时间", style="dim")

    for t in tasks:
        total = len(t.sub_tasks)
        done = sum(1 for s in t.sub_tasks if s.status == TaskStatus.COMPLETED)
        table.add_row(
            t.id[:8],
            t.title[:40],
            t.status.value,
            f"{done}/{total}",
            t.created_at.strftime("%m-%d %H:%M"),
        )
    console.print(table)


@app.command()
def show(
    task_id: str = typer.Argument(..., help="任务ID"),
    logs: bool = typer.Option(False, "--logs", "-l", help="显示Agent思考日志"),
):
    """查看指定任务的详细结果。"""
    task_obj = task_store.get(task_id)
    if not task_obj:
        console.print(f"[red]任务 {task_id} 不存在[/red]")
        raise typer.Exit(1)

    console.print(Panel(f"[bold]任务: {task_obj.title}[/bold]", expand=False))
    console.print(f"状态: {task_obj.status.value}")
    console.print(f"描述: {task_obj.description}")
    console.print()

    # Sub-tasks
    for st in task_obj.sub_tasks:
        status_icon = emoji("ok") if st.status == TaskStatus.COMPLETED else emoji("fail")
        console.print(f"\n{status_icon} [bold]{st.title}[/bold] ([cyan]{st.agent_type}[/cyan])")
        console.print(f"  状态: {st.status.value}")
        if st.result:
            preview = st.result[:300] + "..." if len(st.result) > 300 else st.result
            console.print(f"  结果: {preview}")

        if logs and st.reasoning_log:
            console.print("[dim]  执行日志:[/dim]")
            for log in st.reasoning_log:
                console.print(f"[dim]    - {log}[/dim]")

    # Full result
    if task_obj.final_result:
        console.print(Panel(Markdown(task_obj.final_result[:2000]), title="最终结果", border_style="green"))


def main():
    app()


if __name__ == "__main__":
    main()
