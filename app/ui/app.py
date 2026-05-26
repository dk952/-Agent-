"""Streamlit Web UI for multi-agent-ops system."""

import sys
from pathlib import Path

# Ensure app is importable
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
import time
import json

from app.models.task import Task, TaskStatus, task_store
from app.models.message import MessageType, message_log
from app.core.orchestrator import execute_task
from app.agents.registry import register_all

# Register all agents on import
register_all()

# Page config
st.set_page_config(
    page_title="多Agent协同运营系统",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .agent-card {
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #ddd;
        margin-bottom: 0.5rem;
    }
    .thought-log {
        background-color: #f0f2f6;
        padding: 0.5rem;
        border-radius: 0.3rem;
        font-family: monospace;
        font-size: 0.85rem;
        margin: 0.25rem 0;
    }
    .status-completed { color: #0abf53; font-weight: bold; }
    .status-failed { color: #ff4b4b; font-weight: bold; }
    .status-pending { color: #9e9e9e; }
    .status-running { color: #1c83e1; }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    if "tasks" not in st.session_state:
        st.session_state.tasks = []
    if "current_page" not in st.session_state:
        st.session_state.current_page = "🏠 首页"


# --- Sidebar ---
def render_sidebar():
    with st.sidebar:
        st.title("🤖 多Agent协同运营")
        st.markdown("---")

        # Navigation via query params (single-page app routing)
        current = st.query_params.get("page", "home")
        pages = {
            "home": "🏠 首页",
            "submit": "📋 提交任务",
            "monitor": "📊 任务监控",
            "agents": "🧠 Agent 管理",
        }
        for page_key, page_label in pages.items():
            if st.button(page_label, use_container_width=True,
                         type="primary" if current == page_key else "secondary"):
                st.query_params["page"] = page_key
                st.rerun()

        st.markdown("---")
        st.markdown("### 系统状态")
        tasks = task_store.list_all()
        total = len(tasks)
        completed = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
        running = sum(1 for t in tasks if t.status in (TaskStatus.IN_PROGRESS, TaskStatus.DECOMPOSING))

        col1, col2 = st.columns(2)
        col1.metric("总任务", total)
        col2.metric("进行中", running)
        col1.metric("已完成", completed)
        col2.metric("失败", sum(1 for t in tasks if t.status == TaskStatus.FAILED))

        # Provider info
        from app.config import settings
        st.markdown(f"**LLM Provider**: {settings.provider}")
        st.markdown(f"**Model**: {settings.active_config['model']}")

        if not settings.is_configured:
            st.warning("⚠️ LLM 未配置，请在 .env 文件中设置 API Key")


# --- Home Page ---
def render_home():
    st.title("🤖 多Agent协同运营自动化系统")
    st.markdown("---")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        ### 🧠 智能编排
        任务自动分解为DAG子任务，按依赖关系调度Agent协作执行
        """)
    with col2:
        st.markdown("""
        ### 👥 多Agent协作
        8个专业Agent各司其职：调研、内容、数据、监控、通知、质检、决策、记忆
        """)
    with col3:
        st.markdown("""
        ### 🔄 长链推理
        Think→Act→Observe循环，质检反馈闭环，确保输出质量
        """)

    st.markdown("---")
    st.markdown("### 🚀 快速开始")
    st.markdown("在侧边栏点击 **📋 提交任务** 开始一个新的运营任务，或查看下方已有任务。")

    # Recent tasks
    tasks = task_store.list_all()
    if tasks:
        st.markdown("### 📋 最近任务")
        for t in reversed(tasks[-5:]):
            status_color = {
                TaskStatus.COMPLETED: "🟢",
                TaskStatus.FAILED: "🔴",
                TaskStatus.IN_PROGRESS: "🟡",
                TaskStatus.DECOMPOSING: "🟡",
                TaskStatus.PENDING: "⚪",
            }.get(t.status, "⚪")

            with st.expander(f"{status_color} [{t.status.value}] {t.title} ({t.id[:8]})"):
                st.markdown(f"**描述**: {t.description}")
                st.markdown(f"**优先级**: {t.priority.value}")
                st.markdown(f"**创建时间**: {t.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
                if t.completed_at:
                    st.markdown(f"**完成时间**: {t.completed_at.strftime('%Y-%m-%d %H:%M:%S')}")

                if t.sub_tasks:
                    st.markdown("**子任务:**")
                    for stask in t.sub_tasks:
                        icon = "✅" if stask.status == TaskStatus.COMPLETED else "❌" if stask.status == TaskStatus.FAILED else "⏳"
                        st.markdown(f"{icon} **[{stask.agent_type}]** {stask.title}")

                if t.final_result:
                    with st.expander("查看完整结果"):
                        st.markdown(t.final_result)


# --- Submit Task Page ---
def render_submit():
    st.title("📋 提交运营任务")
    st.markdown("---")

    with st.form("task_form"):
        title = st.text_input("任务标题", placeholder="例如: 新能源汽车市场分析报告")
        description = st.text_area(
            "任务描述",
            placeholder="详细描述你需要完成的任务...",
            height=150,
            help="描述越详细，Agent分解和执行越准确",
        )
        priority = st.select_slider("优先级", options=["low", "medium", "high"], value="medium")

        col1, col2 = st.columns([1, 5])
        submitted = col1.form_submit_button("🚀 提交任务", use_container_width=True)
        example = col2.form_submit_button("📝 填入示例任务", use_container_width=True)

    if example:
        st.session_state.example_clicked = True
        st.rerun()

    if st.session_state.get("example_clicked"):
        st.session_state.example_clicked = False
        # We'll use the form values directly via st.experimental_set_query_params or rerun approach
        title = "新能源汽车市场分析与运营策略报告"
        description = """请完成以下任务：
1. 调研2024-2025年中国新能源汽车市场现状，包括市场规模、主要玩家、竞争格局
2. 分析头部企业（比亚迪、特斯拉、蔚来、小鹏等）的产品策略和市场表现
3. 基于调研数据，生成一份完整的市场分析报告
4. 提出针对性的运营策略建议
5. 对最终报告进行质量审核"""
        priority = "high"
        st.info("示例任务已填入，点击「提交任务」开始执行")
        # Store in session state
        st.session_state.example_title = title
        st.session_state.example_desc = description
        st.session_state.example_priority = priority

    if submitted:
        task_title = title or (st.session_state.get("example_title") or "运营任务")
        task_desc = description or (st.session_state.get("example_desc") or "")

        if not task_desc:
            st.error("请输入任务描述")
            st.stop()

        with st.status("⏳ 任务执行中...", expanded=True) as status:
            task_obj = Task(title=task_title, description=task_desc, priority=priority)  # type: ignore
            task_store.add(task_obj)
            st.info(f"任务已创建: {task_obj.id}")
            st.info("🧠 Orchestrator 正在分解任务...")

            # Execute
            final_result = execute_task(task_obj.id)
            task_obj = task_store.get(task_obj.id)

            # Show sub-task results as they complete
            st.success(f"✅ 任务完成！状态: {task_obj.status.value}")

        # Show results
        st.markdown("---")
        st.markdown("### 📊 执行结果")

        if task_obj.sub_tasks:
            for stask in task_obj.sub_tasks:
                icon = "✅" if stask.status == TaskStatus.COMPLETED else "❌" if stask.status == TaskStatus.FAILED else "⏳"
                with st.expander(f"{icon} [{stask.agent_type}] {stask.title}", expanded=True):
                    if stask.result:
                        st.markdown(stask.result)
                    if stask.reasoning_log:
                        st.markdown("**执行日志:**")
                        for log in stask.reasoning_log:
                            st.caption(log)

        if task_obj.final_result:
            st.markdown("---")
            st.markdown("### 📝 最终汇总报告")
            st.markdown(task_obj.final_result)

        st.success("任务已全部完成！")


# --- Monitor Page ---
def render_monitor():
    st.title("📊 任务监控")
    st.markdown("---")

    tasks = task_store.list_all()
    if not tasks:
        st.info("暂无任务")
        return

    # Summary metrics
    total = len(tasks)
    completed = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
    failed = sum(1 for t in tasks if t.status == TaskStatus.FAILED)
    running = sum(1 for t in tasks if t.status in (TaskStatus.IN_PROGRESS, TaskStatus.DECOMPOSING))

    cols = st.columns(4)
    cols[0].metric("总任务", total)
    cols[1].metric("已完成", completed)
    cols[2].metric("进行中", running)
    cols[3].metric("失败", failed)

    st.markdown("---")

    # Task list
    for t in reversed(tasks):
        with st.expander(f"[{t.status.value}] {t.title} ({t.id[:8]})"):
            col1, col2 = st.columns(2)
            col1.markdown(f"**创建**: {t.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
            if t.completed_at:
                col2.markdown(f"**完成**: {t.completed_at.strftime('%Y-%m-%d %H:%M:%S')}")

            # Sub-task progress
            if t.sub_tasks:
                st.markdown("**子任务进度:**")
                progress_data = []
                for stask in t.sub_tasks:
                    status = stask.status.value
                    color = "🟢" if status == "completed" else "🔴" if status == "failed" else "🟡"
                    progress_data.append(f"{color} [{stask.agent_type}] {stask.title}")
                st.markdown("\n".join(f"- {d}" for d in progress_data))

                # Agent execution details
                st.markdown("**Agent执行详情:**")
                for stask in t.sub_tasks:
                    if stask.reasoning_log:
                        with st.expander(f"[{stask.agent_type}] {stask.title} 日志"):
                            for log in stask.reasoning_log:
                                st.caption(log)


# --- Agent Management Page ---
def render_agents():
    st.title("🧠 Agent 管理")
    st.markdown("---")

    agents_info = [
        ("researcher", "研究Agent", "🔍", "信息检索、竞品分析、行业研究", "负责收集和分析各类信息，从多维度整合数据"),
        ("content", "内容Agent", "✍️", "文案撰写、报告生成、翻译", "生成高质量的中文内容，支持多种格式输出"),
        ("data_analyzer", "数据Agent", "📊", "数据分析、可视化、报表", "多维度数据分析，生成可视化报告"),
        ("monitor", "监控Agent", "📡", "指标监控、异常检测", "定义和跟踪业务KPI，发现异常模式"),
        ("notifier", "通知Agent", "📬", "多渠道消息推送", "支持邮件、钉钉、企业微信等通知渠道"),
        ("quality_checker", "质检Agent", "✅", "内容审核、一致性校验", "检查输出质量和准确性，提供改进建议"),
        ("decision", "决策Agent", "🎯", "方案评估、决策建议", "多维度方案评估，提供量化决策建议"),
        ("memory_agent", "记忆Agent", "🧠", "知识存储、经验检索", "跨任务知识管理，支持向量检索"),
    ]

    for agent_type, name, icon, capability, description in agents_info:
        with st.container():
            st.markdown(f"""
            <div class="agent-card">
                <h3>{icon} {name} <code style="font-size:0.8rem">{agent_type}</code></h3>
                <p><strong>能力:</strong> {capability}</p>
                <p>{description}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### ⚙️ LLM 配置")
    from app.config import settings
    st.markdown(f"**当前 Provider**: `{settings.provider}`")
    st.markdown(f"**模型**: `{settings.active_config['model']}`")
    st.markdown(f"**API Base**: `{settings.active_config['api_base']}`")


# --- Router ---
def main():
    init_session_state()

    # Parse query params for page routing
    query_params = st.query_params
    page = query_params.get("page", "home")

    if page == "submit":
        render_submit()
    elif page == "monitor":
        render_monitor()
    elif page == "agents":
        render_agents()
    else:
        render_home()

    render_sidebar()


if __name__ == "__main__":
    main()
