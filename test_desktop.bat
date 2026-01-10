@echo off
chcp 65001 >nul
echo ╔══════════════════════════════════════════════════════════╗
echo ║                                                          ║
echo ║        Word AI - 桌面版测试运行                          ║
echo ║        Quick Test Runner                                 ║
echo ║                                                          ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

echo 正在启动桌面应用(开发模式)...
echo.
echo 提示:
echo - 首次启动需要 5-10 秒初始化
echo - 如果窗口空白,请检查后端服务是否启动
echo - 按 Ctrl+C 可以终止
echo.

python desktop_launcher.py

if errorlevel 1 (
    echo.
    echo ❌ 启动失败，可能的原因:
    echo   1. 缺少依赖: pip install -r desktop_requirements.txt
    echo   2. 端口 5000 被占用
    echo   3. 缺少 backend 目录或依赖
    echo.
    pause
)
