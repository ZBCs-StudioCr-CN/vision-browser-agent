# 贡献指南

感谢你对 Vision Browser Agent 的兴趣！欢迎提交 Issue 和 Pull Request。

## 开发环境搭建

```bash
# 克隆项目
git clone https://github.com/ZBCs-StudioCr-CN/vision-browser-agent.git
cd vision-browser-agent

# 安装开发依赖
pip install -e ".[dev]"

# 安装浏览器内核
playwright install chromium
```

## 代码规范

- 使用 Black 格式化代码
- 使用 isort 整理 import
- 遵循 PEP 8 规范

```bash
# 格式化代码
black src/ examples/
isort src/ examples/
```

## 提交 PR 流程

1. Fork 本仓库
2. 创建你的特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交你的修改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启一个 Pull Request

## 报告 Issue

提交 Issue 时请包含：
- 操作系统和 Python 版本
- 详细的问题描述
- 复现步骤
- 期望行为

## 功能建议

欢迎提出新功能建议，请说明：
- 功能描述
- 使用场景
- 期望的 API 设计
