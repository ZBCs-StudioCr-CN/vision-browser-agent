"""
模型推理模块
支持两种模式：
1. 本地 GGUF 推理（内置 llama.cpp，开箱即用）
2. 远程 API 推理（兼容 Ollama/vLLM/LM Studio）
"""

from .model_config import MODEL_REGISTRY, DEFAULT_MODEL, ModelConfig
from .model_manager import ModelManager
from .llama_cpp_engine import LocalVisionEngine

__all__ = [
    "MODEL_REGISTRY",
    "DEFAULT_MODEL",
    "ModelConfig",
    "ModelManager",
    "LocalVisionEngine",
]
