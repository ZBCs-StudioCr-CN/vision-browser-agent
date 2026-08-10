@echo off
chcp 65001 >nul
echo ============================================
echo   GitHub 一键发布脚本
echo ============================================
echo.

REM 检查 Git
git --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到 Git，请先安装 Git
    echo 下载地址: https://git-scm.com/download/win
    pause
    exit /b 1
)

REM 初始化 Git 仓库
if not exist .git (
    echo [1/5] 初始化 Git 仓库...
    git init
    git add .
    git commit -m "Initial commit: Vision Browser Agent v1.0.0"
) else (
    echo [1/5] Git 仓库已存在
    git add .
    git commit -m "Update: Vision Browser Agent"
)
echo.

REM 设置远程仓库
echo [2/5] 设置远程仓库...
git remote remove origin >nul 2>&1
git remote add origin https://github.com/ZBCs-StudioCr-CN/vision-browser-agent.git
echo.

echo [3/5] 推送到 GitHub...
echo.
echo ============================================
echo   请确认以下信息：
echo   用户名: ZBCs-StudioCr-CN
echo   仓库名: vision-browser-agent
echo ============================================
echo.
echo 如果仓库还未创建，请先在 GitHub 创建：
echo https://github.com/new?repo_name=vision-browser-agent
echo.
echo 按任意键开始推送...
pause >nul

git branch -M main
git push -u origin main

if errorlevel 1 (
    echo.
    echo 推送失败！可能的原因：
    echo 1. 仓库未创建 - 请先去 GitHub 创建仓库
    echo 2. 未登录 GitHub - 请运行 git config 配置账号
    echo 3. 网络问题 - 请检查网络连接
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================
echo   发布成功！
echo ============================================
echo.
echo 项目地址: https://github.com/ZBCs-StudioCr-CN/vision-browser-agent
echo.
pause
