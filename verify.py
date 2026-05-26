#!/usr/bin/env python3
"""Multi-Agent Ops — System Verification Script.

Run this to verify the installation is correct:
    python verify.py
"""

import sys
from pathlib import Path

PASS = 0
FAIL = 0

def check(description: str, condition: bool, hint: str = ""):
    global PASS, FAIL
    if condition:
        print(f"  [PASS] {description}")
        PASS += 1
    else:
        print(f"  [FAIL] {description}")
        if hint:
            print(f"         -> {hint}")
        FAIL += 1


print("=" * 56)
print("  多Agent协同运营自动化系统 — 环境验证")
print("=" * 56)
print()

# --- Python ---
print("[1] Python 环境")
check("Python >= 3.10", sys.version_info >= (3, 10),
      f"当前版本: {sys.version_info.major}.{sys.version_info.minor}，请升级到 3.10+")

print()

# --- Core imports ---
print("[2] 核心模块导入")
try:
    from app.config import settings
    check("config.py 加载成功", True)
    check(f"LLM Provider: {settings.provider}", True)
    check(f"Model: {settings.active_config['model']}", True)

    configured = settings.is_configured
    check("API Key 已配置", configured,
          "请在 .env 文件中设置 DEEPSEEK_API_KEY (或对应 Provider 的 Key)")

except Exception as e:
    check("config.py 加载失败", False, str(e))

print()

# --- Models ---
print("[3] 数据模型")
try:
    from app.models.task import Task, TaskStatus, SubTask, task_store
    check("task.py 加载成功", True)

    t = Task(title="测试任务", description="测试描述")
    task_store.add(t)
    check("Task 创建 & 存储正常", task_store.get(t.id) is not None)

    st = SubTask(title="子任务", description="子任务描述", agent_type="researcher")
    t.sub_tasks.append(st)
    check("SubTask 创建正常", st.id is not None)

    from app.models.message import Message, MessageType, message_log
    check("message.py 加载成功", True)

    msg = Message(task_id=t.id, agent_type="test", msg_type=MessageType.SYSTEM, content="test")
    message_log.add(msg)
    check("Message 创建 & 存储正常", len(message_log.get_by_task(t.id)) == 1)

    # Cleanup
    task_store.remove(t.id)
    message_log.clear()

except Exception as e:
    check("数据模型加载失败", False, str(e))

print()

# --- Core engine ---
print("[4] 核心引擎")
try:
    from app.core.llm import chat_str, get_client, get_model
    check("llm.py 加载成功", True)
    try:
        base_url = str(get_client().base_url)
        check(f"API Base: {base_url}", True)
    except Exception as e:
        check(f"API Base 获取", False, str(e))

    from app.core.blackboard import Blackboard, get_blackboard, clear_blackboard
    bb = get_blackboard("test")
    bb.set("key", "value")
    check("Blackboard 读/写正常", bb.get("key") == "value")
    clear_blackboard("test")

    from app.core.memory import ShortTermMemory, LongTermMemory
    stm = ShortTermMemory(max_size=5)
    stm.add("user", "hello")
    stm.add("assistant", "world")
    check("ShortTermMemory 正常", len(stm.get_all()) == 2)
    check("ShortTermMemory 滑动窗口", stm.max_size == 5)

    ltm = LongTermMemory()
    check("LongTermMemory 初始化", True)
    if ltm.is_available():
        check("ChromaDB 可用", True)
    else:
        check("ChromaDB 不可用 (降级运行)", True,
              "使用 pip install chromadb 安装后可启用长期记忆")

    from app.core.orchestrator import execute_task, decompose_task, register_agent, get_agent
    check("orchestrator.py 加载成功", True)

except Exception as e:
    check("核心引擎加载失败", False, str(e))

print()

# --- Agents ---
print("[5] Agent 系统")
try:
    from app.agents.base import BaseAgent
    agent = BaseAgent()
    check("BaseAgent 初始化正常", agent.agent_type == "base")

    from app.agents.registry import register_all
    register_all()

    expected_agents = ["researcher", "content", "data_analyzer", "monitor",
                       "notifier", "quality_checker", "decision", "memory_agent"]
    for agent_type in expected_agents:
        func = get_agent(agent_type)
        check(f"Agent [{agent_type}] 已注册", func is not None,
              f"注册失败，请检查 app/agents/{agent_type}.py")

except Exception as e:
    check("Agent 系统加载失败", False, str(e))

print()

# --- Tools ---
print("[6] 工具集")
try:
    from app.tools.web_search import web_search, format_search_results
    from app.tools.document import generate_report, format_table
    from app.tools.data_tools import analyze_trend, summarize_stats
    from app.tools.notification import send_email, format_dingtalk_message

    check("web_search.py 加载成功", True)
    check("document.py 加载成功", True)
    check("data_tools.py 加载成功", True)
    check("notification.py 加载成功", True)

    # Test document tools
    table = format_table(["A", "B"], [["1", "2"]])
    check("format_table 正常", "| A | B |" in table)

    # Test data tools
    data = [{"label": "Jan", "value": 100}, {"label": "Feb", "value": 200}]
    trend = analyze_trend(data)
    check("analyze_trend 正常", "上升" in trend or "UP" in trend)

    report = generate_report("Test", [{"heading": "S1", "content": "C1"}])
    check("generate_report 正常", "# Test" in report)

except Exception as e:
    check("工具集加载失败", False, str(e))

print()

# --- CLI ---
print("[7] CLI 入口")
try:
    from app.cli.main import app
    check("CLI app 加载成功", True)

    # Check commands exist
    cmd_names = []
    for info in app.registered_commands:
        name = info.name or (info.callback.__name__ if info.callback else "?")
        cmd_names.append(name)
    for cmd in ["run", "plan", "list", "show"]:
        check(f"CLI 命令 [{cmd}] 可用", cmd in cmd_names,
              f"已注册: {cmd_names}")

except Exception as e:
    check("CLI 加载失败", False, str(e))

print()

# --- Web UI ---
print("[8] Web UI 入口")
try:
    import streamlit
    check(f"Streamlit 已安装 (version: {streamlit.__version__})", True)
    ui_path = Path(__file__).parent / "app" / "ui" / "app.py"
    check("UI 文件存在", ui_path.exists(), f"文件不存在: {ui_path}")
except ImportError:
    check("Streamlit 未安装", False, "pip install streamlit")
except Exception as e:
    check("Web UI 检查异常", False, str(e))

print()

# --- Summary ---
print("=" * 56)
total = PASS + FAIL
print(f"  结果: {PASS}/{total} 通过", end="")
if FAIL == 0:
    print(" 🎉 系统就绪！")
else:
    print(f", {FAIL} 项待修复")
print("=" * 56)
print()

if FAIL > 0:
    print("提示:")
    print("  1. 确保已安装依赖: pip install -r requirements.txt")
    print("  2. 确保已配置 .env 文件中的 API Key")
    print("  3. 如使用 Chrome/Firefox, Streamlit Web UI 无额外依赖")
    print()
    sys.exit(1)
else:
    print("启动命令:")
    print("  CLI:  python run_cli.py run \"你的任务\"")
    print("  Web:  streamlit run app/ui/app.py")
    print("  Win:  double-click start_web.bat")
    print()
