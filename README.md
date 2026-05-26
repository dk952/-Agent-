# 多Agent协同运营自动化系统

Multi-Agent Collaborative Operations Automation System

基于 DeepSeek / 通义千问 / OpenAI 的多智能体协作框架，支持任务自动分解、长链推理、多 Agent 并行协作。

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置 API Key（编辑 .env 文件）
#   把 DEEPSEEK_API_KEY 换成你的 key
#   可在 https://platform.deepseek.com/ 免费获取

# 3. 启动 Web 界面
streamlit run run_web.py

# 4. 或使用 CLI
python run_cli.py run "你的运营任务"
```

## 系统架构

```
用户任务 → Orchestrator 分解为 DAG
  → 8个 Agent 并行执行 (Think→Act→Observe)
  → 质检 Agent 评审（不合格回退）
  → 结果合成 → 最终报告
```

| Agent | 职责 |
|-------|------|
| 研究Agent | 信息检索、竞品分析、行业调研 |
| 内容Agent | 文案撰写、报告生成、翻译 |
| 数据Agent | 数据分析、可视化、报表 |
| 监控Agent | 指标监控、异常检测 |
| 通知Agent | 邮件/钉钉/企业微信推送 |
| 质检Agent | 内容审核、一致性校验 |
| 决策Agent | 方案评估、风险分析 |
| 记忆Agent | 长期记忆、知识检索 |

## CLI 命令

```bash
python run_cli.py run "任务描述"                  # 提交并执行任务
python run_cli.py plan "任务描述"                  # 仅查看分解计划
python run_cli.py list                             # 查看任务列表
python run_cli.py show <task_id>                   # 查看任务详情
python run_cli.py show <task_id> --logs            # 查看含日志的详情
```

## 配置

编辑 `.env` 文件切换 LLM Provider：

```
LLM_PROVIDER=deepseek    # deepseek | openai | qwen | ollama
```

## 项目结构

```
multi-agent-ops/
├── run_cli.py            # CLI 入口
├── run_web.py            # Web UI 入口
├── .env                  # 配置文件
├── requirements.txt      # 依赖
├── app/
│   ├── agents/           # 8 个 Agent 实现
│   ├── core/             # 核心引擎 (LLM/Orchestrator/Memory)
│   ├── models/           # 数据模型
│   ├── tools/            # 工具集
│   ├── cli/              # CLI 界面 (Typer + Rich)
│   └── ui/               # Web 界面 (Streamlit)
└── pyproject.toml        # 项目元数据
```
