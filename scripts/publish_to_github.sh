#!/bin/bash
# GitHub 一键发布脚本 (Linux/macOS)

set -e

echo "============================================"
echo "  GitHub 一键发布脚本"
echo "============================================"
echo ""

# 检查 Git
if ! command -v git &> /dev/null; then
    echo "错误: 未找到 Git，请先安装 Git"
    exit 1
fi

# 初始化 Git 仓库
if [ ! -d ".git" ]; then
    echo "[1/5] 初始化 Git 仓库..."
    git init
    git add .
    git commit -m "Initial commit: Vision Browser Agent v1.0.0"
else
    echo "[1/5] Git 仓库已存在"
    git add .
    git commit -m "Update: Vision Browser Agent" || true
fi
echo ""

# 设置远程仓库
echo "[2/5] 设置远程仓库..."
git remote remove origin 2>/dev/null || true
git remote add origin https://github.com/ZBCs-StudioCr-CN/vision-browser-agent.git
echo ""

echo "[3/5] 推送到 GitHub..."
echo ""
echo "============================================"
echo "  请确认以下信息："
echo "  用户名: ZBCs-StudioCr-CN"
echo "  仓库名: vision-browser-agent"
echo "============================================"
echo ""
echo "如果仓库还未创建，请先在 GitHub 创建："
echo "https://github.com/new?repo_name=vision-browser-agent"
echo ""
read -p "按回车键开始推送..."

git branch -M main
git push -u origin main

echo ""
echo "============================================"
echo "  发布成功！"
echo "============================================"
echo ""
echo "项目地址: https://github.com/ZBCs-StudioCr-CN/vision-browser-agent"
echo ""
