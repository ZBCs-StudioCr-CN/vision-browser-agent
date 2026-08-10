"""
Vision Browser Agent - 纯视觉驱动浏览器自动化框架
彻底废弃DOM解析，内置Moondream3本地推理，开箱即用

用法：
    from vision_browser_agent import VisualBrowserAgent

    with VisualBrowserAgent() as agent:
        agent.run_task("https://example.com", "点击登录按钮")
"""

from .core.agent import VisualBrowserAgent
from .core.vision_engine import VisionEngine
from .core.human_simulator import HumanMouseSimulator
from .core.browser_capture import BrowserCapture
from .model import LocalVisionEngine, ModelManager, MODEL_REGISTRY, DEFAULT_MODEL

__version__ = "1.0.0"
__author__ = "Vision Browser Agent Team"
__license__ = "MIT"

__all__ = [
    "VisualBrowserAgent",
    "VisionEngine",
    "HumanMouseSimulator",
    "BrowserCapture",
    "LocalVisionEngine",
    "ModelManager",
    "MODEL_REGISTRY",
    "DEFAULT_MODEL",
]
