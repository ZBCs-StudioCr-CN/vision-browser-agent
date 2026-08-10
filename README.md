<div align="center">

# 👁️ Vision Browser Agent

**纯视觉驱动的浏览器自动化框架**

内置 Moondream3 本地推理 · 零 DOM 依赖 · 开箱即用 · 风控对抗

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-orange.svg)](pyproject.toml)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)]()

[**快速开始**](#快速开始) •
[**使用文档**](#使用方式) •
[**项目架构**](#项目架构) •
[**模型选型**](#模型选型) •
[**常见问题**](#常见问题)

</div>

---

## 🎯 这是什么？

Vision Browser Agent 是一个**完全靠眼睛看截图**来操作浏览器的自动化工具。

跟传统的 Selenium / Playwright 不一样——它不读 HTML、不写 XPath、不解析 DOM，而是像人一样：**看屏幕 → 识别按钮 → 移动鼠标 → 点击**。

内置 Moondream3 视觉大模型，本地推理，不需要装 Ollama，不需要 API Key，下载完直接用。

> 🚨 **适用场景**：小红书/抖音等图标按钮为主的网页、Canvas 游戏、Shadow DOM、Electron 客户端、所有 DOM 解析不了的场景
>
> ⚠️ **不适用**：需要精确数据抓取的场景（那还是用 DOM 解析更快更准）

## ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 👁️ **纯视觉驱动** | 零 DOM 依赖，只看截图干活，Canvas/Shadow DOM/图标通吃 |
| 🚀 **开箱即用** | 内置 llama.cpp 推理引擎，自动下载模型，无需装 Ollama |
| 🖱️ **拟人鼠标** | 贝塞尔曲线 + 变速 + 终点抖动，完全模拟人手轨迹 |
| ⌨️ **拟人输入** | 逐字打字带随机间隔，不是整段粘贴 |
| 🔌 **Python SDK** | 标准包，`pip install` 一行代码调用 |
| 💻 **CLI 工具** | 命令行直接跑任务，不用写代码 |
| 🔒 **隐私安全** | 完全本地推理，截图不上传云端 |
| ⚡ **轻量高效** | 0.5B 模型仅 375MB，1GB 显存就能跑 |

---

## 快速开始

### 方式一：一键安装（推荐）

```bash
# Windows
scripts\install_windows.bat

# Linux / macOS
chmod +x scripts/install_linux.sh
./scripts/install_linux.sh
```

### 方式二：手动安装

```bash
# 1. 安装包
pip install -e .

# 2. 安装浏览器内核
playwright install chromium

# 3. 下载默认模型（可选，首次运行会自动下载）
vba model download moondream3-0.5b-q4
```

### 30 秒跑起来

```bash
# 命令行直接用
vba run --url https://www.baidu.com --task "搜索 Hello World"
```

---

## 使用方式

### Python SDK 调用

```python
from vision_browser_agent import VisualBrowserAgent

# 启动Agent（自动模式：优先本地推理）
with VisualBrowserAgent() as agent:
    # 执行任务
    result = agent.run_task(
        url="https://www.baidu.com",
        task_prompt="在搜索框输入 Hello World，点击搜索按钮",
    )

print(result)
```

### 强制本地模式（推荐，零外部依赖）

```python
agent = VisualBrowserAgent(
    vision_mode="local",              # 强制本地GGUF推理
    model_name="moondream3-0.5b-q4",  # 模型名称
    n_gpu_layers=-1,                  # 全部GPU层加速
    enable_human_mouse=True,          # 拟人鼠标
    headless=False,                   # 显示浏览器窗口
)
```

### 远程 API 模式（兼容 Ollama/vLLM/LM Studio）

```python
agent = VisualBrowserAgent(
    vision_mode="remote",
    vision_api_base="http://localhost:11434/v1",
    vision_api_model="moondream3:0.5b",
)
```

### 小红书发布示例

```python
agent = VisualBrowserAgent(
    enable_human_mouse=True,
    mouse_speed_factor=1.0,
    min_action_delay=0.3,
    max_action_delay=1.0,
    # user_data_dir="./chrome_data",  # 保留登录态
)

result = agent.run_task(
    url="https://www.xiaohongshu.com/",
    task_prompt="点击底部发布按钮，上传图片，填写文案，点击发布",
)
```

### CLI 命令行

```bash
# 查看帮助
vba --help

# 运行任务
vba run --url https://example.com --task "点击登录按钮"

# 列出支持的模型
vba model list

# 下载模型
vba model download moondream3-0.5b-q4

# 查看模型信息
vba model info moondream3-0.5b-q4
```

---

## 项目架构

```
vision_browser_agent/
├── core/
│   ├── agent.py              # Agent 主循环（纯视觉 ReAct）
│   ├── vision_engine.py      # 统一视觉引擎（本地/远程双模式）
│   ├── human_simulator.py    # 拟人鼠标模拟器（贝塞尔曲线）
│   └── browser_capture.py    # 浏览器截图管理
├── model/
│   ├── llama_cpp_engine.py   # llama.cpp 本地推理引擎
│   ├── model_manager.py      # 模型下载、校验、管理
│   └── model_config.py       # 模型配置、下载地址
├── utils/
│   ├── image_compress.py     # 截图压缩工具
│   └── dpi_calibrate.py      # Windows DPI 缩放换算
└── cli.py                    # 命令行工具
```

### 执行流程

```
用户任务
    ↓
启动浏览器 + 加载本地模型
    ↓
┌─────────────────────────┐
│  循环执行（最多N步）    │
│  1. 截取当前页面截图    │
│  2. Moondream3 视觉推理 │
│  3. 输出动作 + 坐标     │
│  4. 拟人鼠标执行动作    │
│  5. 等待页面变化        │
└─────────────────────────┘
    ↓
动作=done → 任务完成
```

---

## 模型选型

| 模型 | 显存占用 | 文件大小 | 适用场景 |
|------|----------|----------|----------|
| **moondream3-0.5b-q4** | ~1GB | 375MB | 日常UI点击、轻量自动化 **【推荐主力】** |
| moondream3-0.5b-q8 | ~1.5GB | 700MB | 更高精度，显存充足可选 |
| moondream3-9b-q4 | ~7GB | 6GB | 复杂页面、高精度识别（备用兜底） |
| minicpm-v-2_6-q4 | ~5GB | 4GB | 中文OCR更强，文档场景 |

> **默认推荐 moondream3-0.5b-q4**：375MB 体积，1GB 显存，UI 点位识别效果优秀，性价比最高。

---

## 配置说明

| 参数 | 默认值 | 说明 |
|------|--------|------|
| vision_mode | auto | 视觉模式 auto/local/remote |
| model_name | moondream3-0.5b-q4 | 本地模型名称 |
| n_gpu_layers | -1 | GPU层数，-1=全部 |
| headless | False | 是否无头模式 |
| viewport_width | 1280 | 视口宽度 |
| viewport_height | 800 | 视口高度 |
| user_data_dir | None | Chrome用户数据目录（保留登录） |
| enable_human_mouse | True | 启用拟人鼠标轨迹 |
| mouse_speed_factor | 1.0 | 鼠标速度系数 |
| min_action_delay | 0.2 | 动作间最小停顿(秒) |
| max_action_delay | 0.8 | 动作间最大停顿(秒) |
| scale_factor | 自动检测 | Windows DPI缩放系数 |
| max_steps | 50 | 最大执行步数 |

---

## 与其他方案对比

| 维度 | browser-use 原版 | Selenium / Playwright | **vision-browser-agent** |
|------|------------------|-----------------------|--------------------------|
| 页面感知 | DOM树解析 | DOM树解析 | **纯截图视觉识别** |
| 定位方式 | 元素索引 | CSS/XPath选择器 | **视觉模型输出像素坐标** |
| 图标/Canvas | 无法识别 | 无法识别 | **完美支持** |
| 鼠标执行 | 原生直线 | 原生直线 | **贝塞尔曲线拟人轨迹** |
| 外部依赖 | LLM API服务 | 浏览器驱动 | **内置推理引擎，零依赖** |
| 显存需求 | 无（纯文本LLM） | 无 | **~1GB（Moondream3 0.5B）** |
| 风控对抗 | 弱 | 弱 | **强** |
| 隐私安全 | 截图上传云端 | 本地 | **完全本地推理** |

---

## 常见问题

### Q: 必须要有 GPU 吗？
A: 不是必须。CPU 也能跑，0.5B 模型 CPU 推理约 2-5 秒/步，日常使用足够。有 NVIDIA GPU 会快很多。

### Q: Windows 高分屏坐标偏移怎么办？
A: 已内置自动 DPI 检测，125%/150% 缩放都能自动适配。也可以手动指定 `scale_factor`。

### Q: 能用于批量操作账号吗？
A: 技术上可以，但请注意平台规则和账号风控。即使有拟人鼠标，高频批量操作仍可能触发风控。

### Q: 支持哪些浏览器？
A: 目前基于 Playwright，支持 Chromium 内核（Chrome/Edge）。

### Q: 能识别中文吗？
A: Moondream3 基础中文识别没问题。如果是大量中文文字场景，建议换 MiniCPM-V 等中文优化模型。

---

## 注意事项

1. **坐标精度**：0.5B 小模型坐标有 ±5-10px 误差，已通过终点抖动和拟人鼠标自然容错
2. **复杂任务**：建议把复杂任务拆成多个简单步骤，配合文本大模型做任务规划
3. **平台风控**：请合理使用，遵守各平台用户协议
4. **模型能力边界**：小模型擅长 UI 点位识别，不擅长复杂逻辑推理和长文本理解

---

## Roadmap

- [ ] 支持更多视觉模型（Qwen-VL、MiniCPM-V、LLaVA）
- [ ] 桌面全局控制模式（不局限于浏览器）
- [ ] 任务录制与回放功能
- [ ] 多标签页支持
- [ ] 失败自动重试与回退机制
- [ ] 可视化操作界面

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

请阅读 [贡献指南](CONTRIBUTING.md) 了解详情。

---

## 📊 Star 历史

[![Star History Chart](https://api.star-history.com/svg?repos=ZBCs-StudioCr-CN/vision-browser-agent&type=Date)](https://star-history.com/#ZBCs-StudioCr-CN/vision-browser-agent&Date)

---

## 👤 作者

**ZBCs-StudioCr-CN**

- GitHub: [@ZBCs-StudioCr-CN](https://github.com/ZBCs-StudioCr-CN)

---

## ⭐ 支持

如果这个项目对你有帮助，欢迎点个 Star ⭐ 支持一下！

---

## 📄 License

MIT © ZBCs-StudioCr-CN
