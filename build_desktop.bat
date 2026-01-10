@echo off
chcp 65001 >nul
echo ╔══════════════════════════════════════════════════════════╗
echo ║                                                          ║
echo ║        Word AI 文档生成系统 - 桌面应用构建工具          ║
echo ║        Desktop App Builder                               ║
echo ║                                                          ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

echo [1/5] 检查环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未找到 Python，请先安装 Python 3.9+
    pause
    exit /b 1
)
echo ✅ Python 环境正常

echo.
echo [2/5] 安装依赖...
echo 正在安装后端依赖...
pip install -q -r backend\requirements.txt
if errorlevel 1 (
    echo ❌ 后端依赖安装失败
    pause
    exit /b 1
)

echo 正在安装桌面应用依赖...
pip install -q -r desktop_requirements.txt
if errorlevel 1 (
    echo ❌ 桌面应用依赖安装失败
    pause
    exit /b 1
)
echo ✅ 依赖安装完成

echo.
echo [3/5] 构建前端 (可选)...
set /p BUILD_FRONTEND="是否构建 Vue 3 前端? (y/n, 默认n): "
if /i "%BUILD_FRONTEND%"=="y" (
    echo 正在构建 Vue 3 前端...
    cd frontend-v2
    call npm install
    if errorlevel 1 (
        echo ❌ npm install 失败
        cd ..
        pause
        exit /b 1
    )
    call npm run build
    if errorlevel 1 (
        echo ❌ 前端构建失败
        cd ..
        pause
        exit /b 1
    )
    cd ..
    echo ✅ 前端构建完成
) else (
    echo ⏩ 跳过前端构建，将使用旧版 HTML 前端
)

echo.
echo [4/5] 打包桌面应用...
echo 正在使用 PyInstaller 打包...
pyinstaller desktop.spec --clean
if errorlevel 1 (
    echo ❌ 打包失败
    pause
    exit /b 1
)
echo ✅ 打包完成

echo.
echo [5/5] 清理临时文件...
if exist build rmdir /s /q build
if exist __pycache__ rmdir /s /q __pycache__
echo ✅ 清理完成

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║                                                          ║
echo ║        ✅ 构建成功!                                      ║
echo ║                                                          ║
echo ║        exe 文件位置:                                     ║
echo ║        dist\WordAI文档生成系统.exe                       ║
echo ║                                                          ║
echo ║        文件大小: ~80-150MB                               ║
echo ║                                                          ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

set /p TEST_RUN="是否立即运行测试? (y/n): "
if /i "%TEST_RUN%"=="y" (
    echo.
    echo 正在启动桌面应用...
    start "" "dist\WordAI文档生成系统.exe"
)

pause
