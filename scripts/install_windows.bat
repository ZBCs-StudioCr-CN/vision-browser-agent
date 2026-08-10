@echo off
chcp 65001 >nul
echo ============================================
echo   Vision Browser Agent 一键安装脚本 (Windows)
echo ============================================
echo.

echo [1/4] 检查 Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到 Python，请先安装 Python 3.9+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)
python --version
echo.

echo [2/4] 安装依赖包...
pip install -e .
if errorlevel 1 (
    echo 错误: 依赖安装失败
    pause
    exit /b 1
)
echo.

echo [3/4] 安装 Playwright 浏览器内核...
playwright install chromium
if errorlevel 1 (
    echo 警告: Playwright 安装失败，可稍后手动执行: playwright install chromium
)
echo.

echo [4/4] 下载默认模型 (moondream3-0.5b-q4)...
python -m vision_browser_agent.cli model download moondream3-0.5b-q4
if errorlevel 1 (
    echo 警告: 模型下载失败，可稍后手动执行: vba model download moondream3-0.5b-q4
)
echo.

echo ============================================
echo   安装完成！
echo ============================================
echo.
echo 快速开始:
echo   vba --help              查看帮助
echo   vba model list          查看支持的模型
echo   vba run --url https://baidu.com --task "搜索 Hello World"
echo.
echo 代码调用:
echo   from vision_browser_agent import VisualBrowserAgent
echo   with VisualBrowserAgent() as agent:
echo       agent.run_task("https://example.com", "点击登录按钮")
echo.
pause
