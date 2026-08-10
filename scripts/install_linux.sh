#!/bin/bash
# Vision Browser Agent 一键安装脚本 (Linux/macOS)

set -e

echo "============================================"
echo "  Vision Browser Agent 一键安装脚本"
echo "============================================"
echo ""

echo "[1/4] 检查 Python..."
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 Python3，请先安装 Python 3.9+"
    exit 1
fi
python3 --version
echo ""

echo "[2/4] 安装依赖包..."
pip3 install -e .
echo ""

echo "[3/4] 安装 Playwright 浏览器内核..."
if command -v playwright &> /dev/null; then
    playwright install chromium
else
    echo "警告: playwright 命令未找到，可稍后手动执行: playwright install chromium"
fi
echo ""

echo "[4/4] 下载默认模型 (moondream3-0.5b-q4)..."
python3 -m vision_browser_agent.cli model download moondream3-0.5b-q4 || {
    echo "警告: 模型下载失败，可稍后手动执行: vba model download moondream3-0.5b-q4"
}
echo ""

echo "============================================"
echo "  安装完成！"
echo "============================================"
echo ""
echo "快速开始:"
echo "  vba --help              查看帮助"
echo "  vba model list          查看支持的模型"
echo "  vba run --url https://baidu.com --task '搜索 Hello World'"
echo ""
echo "代码调用:"
echo "  from vision_browser_agent import VisualBrowserAgent"
echo "  with VisualBrowserAgent() as agent:"
echo "      agent.run_task('https://example.com', '点击登录按钮')"
echo ""
