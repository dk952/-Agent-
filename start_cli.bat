@echo off
chcp 65001 >nul
echo ============================================
echo  多Agent协同运营自动化系统 - CLI 模式
echo ============================================
echo.
python run_cli.py %*
echo.
if "%1"=="" (
    echo 用法: start_cli run "你的任务描述"
    echo 用法: start_cli plan "你的任务描述"
    echo 用法: start_cli list
    echo 用法: start_cli show ^<task_id^>
)
pause
