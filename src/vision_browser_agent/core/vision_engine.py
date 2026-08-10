"""
统一视觉引擎
自动选择本地GGUF推理或远程API推理
本地模式：内置 llama.cpp，开箱即用，无需任何外部服务
远程模式：兼容 Ollama/vLLM/LM Studio 等 OpenAI 格式接口
"""
import base64
from typing import Optional, Dict, Any

from ..model import LocalVisionEngine, DEFAULT_MODEL
from ..utils.dpi_calibrate import detect_windows_dpi_scale


class VisionEngine:
    """
    统一视觉引擎
    自动选择本地或远程推理模式
    """

    def __init__(
        self,
        # 模式选择：auto / local / remote
        mode: str = "auto",
        # 本地模式配置
        model_name: str = DEFAULT_MODEL,
        model_path: Optional[str] = None,
        model_dir: Optional[str] = None,
        n_gpu_layers: int = -1,
        # 远程模式配置
        api_base: str = "http://localhost:11434/v1",
        api_model: str = "moondream3:0.5b",
        api_key: str = "ollama",
        # 通用配置
        temperature: float = 0.0,
        max_tokens: int = 200,
        scale_factor: Optional[float] = None,
        auto_download: bool = True,
    ):
        """
        初始化视觉引擎
        :param mode: 运行模式
            - auto: 自动选择，优先本地，本地不可用则远程
            - local: 强制本地GGUF推理
            - remote: 强制远程API推理
        :param model_name: 本地模型名称
        :param model_path: 本地模型文件路径
        :param model_dir: 模型存储目录
        :param n_gpu_layers: GPU层数
        :param api_base: 远程API地址
        :param api_model: 远程模型名称
        :param api_key: 远程API密钥
        :param temperature: 温度
        :param max_tokens: 最大输出token
        :param scale_factor: DPI缩放系数，None自动检测
        :param auto_download: 自动下载缺失的模型
        """
        self.mode = mode
        self.temperature = temperature
        self.max_tokens = max_tokens

        # 自动检测DPI
        if scale_factor is None:
            self.scale_factor = detect_windows_dpi_scale()
        else:
            self.scale_factor = scale_factor

        # 引擎实例
        self._local_engine: Optional[LocalVisionEngine] = None
        self._remote_available = False
        self._api_base = api_base
        self._api_model = api_model
        self._api_key = api_key

        # 初始化引擎
        self._init_engine(
            mode=mode,
            model_name=model_name,
            model_path=model_path,
            model_dir=model_dir,
            n_gpu_layers=n_gpu_layers,
            auto_download=auto_download,
        )

    def _init_engine(
        self,
        mode: str,
        model_name: str,
        model_path: Optional[str],
        model_dir: Optional[str],
        n_gpu_layers: int,
        auto_download: bool,
    ):
        """初始化引擎"""
        if mode == "local":
            self._init_local(model_name, model_path, model_dir, n_gpu_layers, auto_download)
        elif mode == "remote":
            self._init_remote()
        elif mode == "auto":
            # 优先尝试本地
            try:
                self._init_local(model_name, model_path, model_dir, n_gpu_layers, auto_download)
                self.mode = "local"
            except Exception:
                # 本地失败，尝试远程
                try:
                    self._init_remote()
                    self.mode = "remote"
                except Exception:
                    raise RuntimeError(
                        "本地和远程视觉引擎都不可用\n"
                        "请安装 llama-cpp-python 启用本地推理，或启动 Ollama 远程服务"
                    )

    def _init_local(
        self,
        model_name: str,
        model_path: Optional[str],
        model_dir: Optional[str],
        n_gpu_layers: int,
        auto_download: bool,
    ):
        """初始化本地引擎"""
        self._local_engine = LocalVisionEngine(
            model_name=model_name,
            model_path=model_path,
            model_dir=model_dir,
            n_gpu_layers=n_gpu_layers,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            scale_factor=self.scale_factor,
            auto_download=auto_download,
        )
        # 不在这里加载，延迟加载，第一次推理时再加载

    def _init_remote(self):
        """初始化远程引擎（检查连通性）"""
        import requests

        try:
            resp = requests.get(f"{self._api_base}/models", timeout=3)
            if resp.status_code == 200:
                self._remote_available = True
            else:
                raise ConnectionError(f"远程API返回状态码: {resp.status_code}")
        except Exception as e:
            raise ConnectionError(f"无法连接远程API: {self._api_base}, 错误: {e}")

    def predict_action(
        self,
        image_b64: str,
        task_prompt: str = "",
        custom_instruction: str = "",
    ) -> Dict[str, Any]:
        """
        核心推理接口
        :param image_b64: base64编码的图片
        :param task_prompt: 任务上下文
        :param custom_instruction: 自定义指令
        :return: 动作字典
        """
        if self.mode == "local":
            return self._local_engine.predict_action(
                image_b64, task_prompt, custom_instruction
            )
        elif self.mode == "remote":
            return self._predict_remote(image_b64, task_prompt, custom_instruction)
        else:
            raise RuntimeError(f"未知模式: {self.mode}")

    def _predict_remote(
        self,
        image_b64: str,
        task_prompt: str,
        custom_instruction: str,
    ) -> Dict[str, Any]:
        """远程API推理"""
        import requests
        import json

        system_prompt = self._build_system_prompt(custom_instruction)
        user_prompt = self._build_user_prompt(task_prompt)

        payload = {
            "model": self._api_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": user_prompt},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{image_b64}"},
                        },
                    ],
                },
            ],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self._api_key}",
        }

        try:
            resp = requests.post(
                f"{self._api_base}/chat/completions",
                json=payload,
                headers=headers,
                timeout=30,
            )
            resp.raise_for_status()
            res_json = resp.json()
            content = res_json["choices"][0]["message"]["content"]
            return self._parse_response(content)
        except Exception as e:
            return {"action": "wait", "x": 0, "y": 0, "text": "", "error": str(e)}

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
        """解析模型输出"""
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

    def load_local_model(self):
        """手动加载本地模型"""
        if self._local_engine:
            self._local_engine.load()

    def unload_local_model(self):
        """卸载本地模型，释放显存"""
        if self._local_engine:
            self._local_engine.unload()

    @property
    def current_mode(self) -> str:
        return self.mode

    @property
    def is_local_mode(self) -> bool:
        return self.mode == "local"
