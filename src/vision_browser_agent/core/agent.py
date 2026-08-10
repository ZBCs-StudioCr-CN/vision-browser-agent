"""
纯视觉驱动 Agent 主循环
彻底废弃 DOM 解析，仅靠截图 + 本地/远程VLM视觉识别驱动浏览器操作
"""
import os
import time
import base64
from typing import Optional, Dict, Any, List

from .browser_capture import BrowserCapture
from .vision_engine import VisionEngine
from .human_simulator import HumanMouseSimulator
from ..utils.image_compress import compress_screenshot, image_bytes_to_base64
from ..utils.dpi_calibrate import detect_windows_dpi_scale


class VisualBrowserAgent:
    """
    纯视觉浏览器自动化Agent
    用法：
        agent = VisualBrowserAgent()
        agent.run_task("https://example.com", "点击登录按钮")
        agent.close()
    """

    def __init__(
        self,
        # 视觉引擎模式：auto / local / remote
        vision_mode: str = "auto",
        # 本地模型配置
        model_name: str = "moondream3-0.5b-q4",
        model_path: Optional[str] = None,
        model_dir: Optional[str] = None,
        n_gpu_layers: int = -1,
        auto_download_model: bool = True,
        # 远程API配置
        vision_api_base: str = "http://localhost:11434/v1",
        vision_api_model: str = "moondream3:0.5b",
        vision_api_key: str = "ollama",
        # 浏览器配置
        headless: bool = False,
        viewport_width: int = 1280,
        viewport_height: int = 800,
        user_data_dir: Optional[str] = None,
        chrome_path: Optional[str] = None,
        # 风控配置
        enable_human_mouse: bool = True,
        mouse_speed_factor: float = 1.0,
        min_action_delay: float = 0.2,
        max_action_delay: float = 0.8,
        # DPI配置
        scale_factor: Optional[float] = None,
        # 截图配置
        max_screenshot_long_edge: int = 1280,
        # 循环配置
        max_steps: int = 50,
        step_delay: float = 0.5,
        # 自定义指令
        custom_instruction: str = "",
    ):
        """
        初始化纯视觉Agent
        :param vision_mode: 视觉模式 auto/local/remote
        :param model_name: 本地模型名称
        :param model_path: 本地模型路径
        :param model_dir: 模型存储目录
        :param n_gpu_layers: GPU层数，-1=全部
        :param auto_download_model: 自动下载缺失的模型
        :param vision_api_base: 远程API地址
        :param vision_api_model: 远程模型名称
        :param vision_api_key: 远程API密钥
        :param headless: 是否无头模式
        :param viewport_width: 视口宽度
        :param viewport_height: 视口高度
        :param user_data_dir: 用户数据目录（保留登录）
        :param chrome_path: Chrome路径
        :param enable_human_mouse: 启用拟人鼠标
        :param mouse_speed_factor: 鼠标速度系数
        :param min_action_delay: 最小动作延迟
        :param max_action_delay: 最大动作延迟
        :param scale_factor: DPI缩放系数，None自动检测
        :param max_screenshot_long_edge: 截图长边最大像素
        :param max_steps: 最大步数
        :param step_delay: 每步间隔
        :param custom_instruction: 自定义指令
        """
        # 自动检测DPI缩放
        if scale_factor is None:
            scale_factor = detect_windows_dpi_scale()
        self.scale_factor = scale_factor

        # 视觉引擎
        self.vision_engine = VisionEngine(
            mode=vision_mode,
            model_name=model_name,
            model_path=model_path,
            model_dir=model_dir,
            n_gpu_layers=n_gpu_layers,
            api_base=vision_api_base,
            api_model=vision_api_model,
            api_key=vision_api_key,
            scale_factor=scale_factor,
            auto_download=auto_download_model,
        )

        # 浏览器
        self.browser = BrowserCapture(
            headless=headless,
            viewport_width=viewport_width,
            viewport_height=viewport_height,
            user_data_dir=user_data_dir,
            chrome_path=chrome_path,
        )

        # 拟人鼠标（延迟初始化）
        self.enable_human_mouse = enable_human_mouse
        self.mouse_speed_factor = mouse_speed_factor
        self.min_action_delay = min_action_delay
        self.max_action_delay = max_action_delay
        self.mouse: Optional[HumanMouseSimulator] = None

        # 截图配置
        self.max_screenshot_long_edge = max_screenshot_long_edge

        # 循环配置
        self.max_steps = max_steps
        self.step_delay = step_delay

        # 自定义指令
        self.custom_instruction = custom_instruction

        # 状态
        self._started = False
        self.step_history: List[Dict[str, Any]] = []

    def start(self):
        """启动浏览器和鼠标模拟器"""
        if self._started:
            return

        print(f"[Agent] 视觉模式: {self.vision_engine.current_mode}")

        # 启动浏览器
        self.browser.start()
        page = self.browser.get_page()

        # 初始化鼠标模拟器
        if self.enable_human_mouse:
            self.mouse = HumanMouseSimulator(
                page=page,
                speed_factor=self.mouse_speed_factor,
                min_action_pause=self.min_action_delay,
                max_action_pause=self.max_action_delay,
            )
        else:
            self.mouse = HumanMouseSimulator(page=page)

        self._started = True
        print("[Agent] 启动完成")

    def run_task(self, url: str, task_prompt: str) -> Dict[str, Any]:
        """
        执行完整任务
        :param url: 起始URL
        :param task_prompt: 任务描述
        :return: 执行结果
        """
        self.start()

        # 打开起始页面
        print(f"[Agent] 打开页面: {url}")
        self.browser.navigate(url)
        self.browser.wait_for_load()

        # 主循环
        step = 0
        success = False
        error_msg = ""

        print(f"[Agent] 开始执行任务: {task_prompt[:50]}...")

        while step < self.max_steps:
            step += 1
            print(f"\n[Step {step}]")

            try:
                # 1. 截图
                screenshot_bytes = self.browser.capture_screenshot_bytes()
                img_b64 = base64.b64encode(screenshot_bytes).decode("utf-8")

                # 2. 视觉推理
                action = self.vision_engine.predict_action(
                    image_b64=img_b64,
                    task_prompt=task_prompt,
                    custom_instruction=self.custom_instruction,
                )

                action_type = action.get("action", "wait")
                x = action.get("x", 0)
                y = action.get("y", 0)
                text = action.get("text", "")

                print(f"  动作: {action_type}")
                if x and y:
                    print(f"  坐标: ({x}, {y})")
                if text:
                    print(f"  文本: {text[:30]}")

                # 记录历史
                self.step_history.append({
                    "step": step,
                    "action": action,
                })

                # 3. 执行动作
                if action_type == "done":
                    print(f"\n[完成] 任务已完成，共执行 {step} 步")
                    success = True
                    break

                self._execute_action(action)

                # 4. 等待页面变化
                time.sleep(self.step_delay)
                self.browser.wait_for_load(timeout=2000)

            except Exception as e:
                error_msg = str(e)
                print(f"  [错误] {e}")
                time.sleep(1)
                continue

        if not success and step >= self.max_steps:
            error_msg = f"达到最大步数 {self.max_steps}，任务未完成"
            print(f"\n[超时] {error_msg}")

        return {
            "success": success,
            "steps": step,
            "error": error_msg,
            "history": self.step_history,
            "vision_mode": self.vision_engine.current_mode,
        }

    def _execute_action(self, action: Dict[str, Any]):
        """执行单个动作"""
        action_type = action.get("action", "wait")
        x = action.get("x", 0)
        y = action.get("y", 0)
        text = action.get("text", "")

        if action_type == "click":
            if self.mouse and x and y:
                self.mouse.natural_click(x, y)
        elif action_type == "right":
            if self.mouse and x and y:
                self.mouse.natural_click(x, y, button="right")
        elif action_type == "input":
            if self.mouse and text:
                self.mouse.natural_type(text, click_x=x, click_y=y)
        elif action_type == "scroll_up":
            if self.mouse:
                self.mouse.scroll_up()
        elif action_type == "scroll_down":
            if self.mouse:
                self.mouse.scroll_down()
        elif action_type == "wait":
            time.sleep(1.5)
        elif action_type == "done":
            pass
        else:
            time.sleep(1)

    def get_screenshot(self):
        """获取当前截图（外部调试用）"""
        return self.browser.capture_screenshot_bytes()

    def close(self):
        """关闭所有资源"""
        self.browser.close()
        self._started = False
        print("[Agent] 已关闭")

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
