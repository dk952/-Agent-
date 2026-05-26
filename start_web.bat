@echo off
chcp 65001 >nul
echo ============================================
echo  多Agent协同运营自动化系统 - Web 界面
echo ============================================
echo.
echo 正在启动 Streamlit Web UI...
echo 浏览器打开后即可使用
echo.
streamlit run run_web.py
pause
