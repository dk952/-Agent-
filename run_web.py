#!/usr/bin/env python3
"""Web UI entry point for multi-agent-ops system.

Usage:
    python run_web.py            (launches Streamlit)
    streamlit run run_web.py     (alternative)
"""

import sys
import subprocess
from pathlib import Path

_root = Path(__file__).parent

if __name__ == "__main__":
    # Ensure project root is in path for the subprocess
    env_add = str(_root)
    target = str(_root / "app" / "ui" / "app.py")

    print("=" * 50)
    print("  多Agent协同运营自动化系统 - Web 界面")
    print("=" * 50)
    print(f"  启动中... 请稍候")
    print(f"  浏览器打开 http://localhost:8501")
    print("=" * 50)
    print()

    # Launch Streamlit with the UI app
    cmd = [sys.executable, "-m", "streamlit", "run", target]
    env = {"PYTHONPATH": env_add, "PATH": env_add}
    subprocess.run(cmd, cwd=_root)
