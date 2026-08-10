"""
本地 GGUF 推理引擎（基于 llama.cpp）
内置 Moondream3 多模态推理，无需外部API服务
"""
import os
import base64
import io
from pathlib import Path
from typing import Optional, Dict, Any, List
from PIL import Image

from .model_manager import ModelManager
from .model_config import DEFAULT_MODEL, DEFAULT_INFERENCE_PARAMS


class LocalVisionEngine:
    """
    本地视觉推理引擎
    基于 llama-cpp-python 加载 GGUF 多模态模型
    """

    def __init__(
        self,
        model_name: str = DEFAULT_MODEL,
        model_path: Optional[str] = None,
        model_dir: Optional[str] = None,
        n_ctx: int = 2048,
        n_gpu_layers: int = -1,
        temperature: float = 0.0,
        max_tokens: int = 200,
        scale_factor: float = 1.0,
        auto_download: bool = True,
    ):
        """
        初始化本地视觉推理引擎
        :param model_name: 模型名称（内置模型列表中的名称）
        :param model_path: 直接指定模型文件路径（优先级最高）
        :param model_dir: 模型存储目录
        :param n_ctx: 上下文窗口大小
        :param n_gpu_layers: GPU层数，-1=全部
        :param temperature: 温度
        :param max_tokens: 最大输出token数
        :param scale_factor: DPI缩放系数
        :param auto_download: 自动下载缺失的模型
        """
        self.model_name = model_name
        self.n_ctx = n_ctx
        self.n_gpu_layers = n_gpu_layers
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.scale_factor = scale_factor

        # 模型管理器
        self.model_manager = ModelManager(model_dir=model_dir)

        # 模型路径
        self.model_path = model_path
        if not self.model_path:
            if auto_download:
                self.model_path = self.model_manager.ensure_model(model_name)
            else:
                self.model_path = self.model_manager.get_model_path(model_name)
                if not self.model_path:
                    raise FileNotFoundError(
                        f"模型 {model_name} 未找到，请先下载或指定 model_path"
                    )

        # llama.cpp 模型实例（延迟加载）
        self._model = None
        self._mmproj = None
        self._loaded = False

    def load(self):
        """加载模型到内存/显存"""
        if self._loaded:
            return

        print(f"[引擎] 正在加载模型: {Path(self.model_path).name}")
        print(f"[引擎] 模型路径: {self.model_path}")

        try:
            from llama_cpp import Llama
            from llama_cpp.llama_chat_format import MoondreamChatHandler
        except ImportError:
            raise ImportError(
                "llama-cpp-python 未安装，请运行: pip install llama-cpp-python\n"
                "Windows CUDA加速: pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cu121"
            )

        # Moondream3 专用 chat handler
        chat_handler = MoondreamChatHandler()

        self._model = Llama(
            model_path=self.model_path,
            n_ctx=self.n_ctx,
            n_gpu_layers=self.n_gpu_layers,
            chat_handler=chat_handler,
            verbose=False,
        )

        self._loaded = True
        print(f"[引擎] 模型加载完成")

    def unload(self):
        """卸载模型，释放显存"""
        if self._model:
            del self._model
            self._model = None
        self._loaded = False
        print("[引擎] 模型已卸载")

    def predict_action(
        self,
        image_b64: str,
        task_prompt: str = "",
        custom_instruction: str = "",
    ) -> Dict[str, Any]:
        """
        核心推理：截图 -> 本地模型 -> 动作JSON
        :param image_b64: base64编码的图片
        :param task_prompt: 当前任务上下文
        :param custom_instruction: 自定义附加指令
        :return: 动作字典
        """
        if not self._loaded:
            self.load()

        system_prompt = self._build_system_prompt(custom_instruction)
        user_prompt = self._build_user_prompt(task_prompt)

        try:
            # 构造消息
            messages = [
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": user_prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_b64}"}},
                    ],
                },
            ]

            # 调用模型
            response = self._model.create_chat_completion(
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )

            content = response["choices"][0]["message"]["content"]
            return self._parse_response(content)

        except Exception as e:
            return {"action": "wait", "x": 0, "y": 0, "text": "", "error": str(e)}

    def predict_action_from_path(
        self,
        image_path: str,
        task_prompt: str = "",
        custom_instruction: str = "",
    ) -> Dict[str, Any]:
        """从图片文件推理"""
        with open(image_path, "rb") as f:
            img_b64 = base64.b64encode(f.read()).decode("utf-8")
        return self.predict_action(img_b64, task_prompt, custom_instruction)

    def predict_action_from_pil(
        self,
        image: Image.Image,
        task_prompt: str = "",
        custom_instruction: str = "",
    ) -> Dict[str, Any]:
        """从PIL Image推理"""
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        img_b64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
        return self.predict_action(img_b64, task_prompt, custom_instruction)

    def _build_system_prompt(self, custom_instruction: str = "") -> str:
        """构建系统提示词"""
        prompt = """You are a pure visual UI locator and action planner for browser automation.
You see a screenshot of the current browser page.
Your job is to decide the next single action to take.

RULES:
1. ONLY output valid JSON, NO explanation, NO markdown, NO extra text.
2. Choose exactly ONE action from the list below.
3. x and y are pixel coordinates on the screenshot.
4. For input action, put the text in the text field.

ACTION TYPES:
- click: Left click at (x, y)
- right: Right click at (x, y)
- input: Click at (x, y) then type text
- scroll_up: Scroll page up
- scroll_down: Scroll page down
- wait: Wait for page to load, do nothing
- done: Task is completed, stop

OUTPUT FORMAT:
{"action":"click","x":500,"y":300,"text":""}
"""
        if custom_instruction:
            prompt += f"\nADDITIONAL INSTRUCTIONS:\n{custom_instruction}\n"
        return prompt

    def _build_user_prompt(self, task_prompt: str) -> str:
        """构建用户提示词"""
        if task_prompt:
            return f"Current task: {task_prompt}\nWhat is the next action?"
        return "What is the next action on this screen?"

    def _parse_response(self, content: str) -> Dict[str, Any]:
        """解析模型输出，容错处理"""
        import json

        content = content.strip()
        if content.startswith("```"):
            content = content.strip("`")
            if content.lower().startswith("json"):
                content = content[4:]
        content = content.strip()

        try:
            data = json.loads(content)
            if "x" in data and data["x"]:
                data["x"] = int(float(data["x"]) / self.scale_factor)
            if "y" in data and data["y"]:
                data["y"] = int(float(data["y"]) / self.scale_factor)
            if "action" not in data:
                data["action"] = "wait"
            if "text" not in data:
                data["text"] = ""
            return data
        except json.JSONDecodeError:
            try:
                start = content.find("{")
                end = content.rfind("}") + 1
                if start >= 0 and end > start:
                    json_str = content[start:end]
                    data = json.loads(json_str)
                    if "x" in data and data["x"]:
                        data["x"] = int(float(data["x"]) / self.scale_factor)
                    if "y" in data and data["y"]:
                        data["y"] = int(float(data["y"]) / self.scale_factor)
                    if "action" not in data:
                        data["action"] = "wait"
                    if "text" not in data:
                        data["text"] = ""
                    return data
            except Exception:
                pass
            return {"action": "wait", "x": 0, "y": 0, "text": "", "parse_error": content}

    @property
    def is_loaded(self) -> bool:
        return self._loaded
