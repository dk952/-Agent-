#!/usr/bin/env python3
"""CLI entry point for multi-agent-ops system.

Usage:
    python run_cli.py run "你的运营任务描述"
    python run_cli.py plan "你的运营任务描述"
    python run_cli.py list
    python run_cli.py show <task_id>
"""

import sys
from pathlib import Path

# Ensure project root is in path
sys.path.insert(0, str(Path(__file__).parent))

from app.cli.main import app

if __name__ == "__main__":
    app()
