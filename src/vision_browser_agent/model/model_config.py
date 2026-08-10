"""
Moondream3 模型配置
内置模型下载地址、默认参数、版本信息
"""
from dataclasses import dataclass
from typing import Dict


@dataclass
class ModelConfig:
    """单个模型配置"""
    name: str
    version: str
    file_size_mb: int
    download_url: str
    sha256_hash: str
    description: str
    recommended: bool = False


# 内置支持的模型列表
MODEL_REGISTRY: Dict[str, ModelConfig] = {
    # ========== Moondream3 系列（主力推荐） ==========
    "moondream3-0.5b-q4": ModelConfig(
        name="moondream3-0.5b-q4",
        version="3.0",
        file_size_mb=375,
        download_url="https://huggingface.co/vikhyatk/moondream3/resolve/main/moondream3-0.5b-q4_k_m.gguf",
        sha256_hash="",
        description="Moondream3 0.5B Q4量化，仅需1GB显存，UI定位专用（推荐）",
        recommended=True,
    ),
    "moondream3-0.5b-q8": ModelConfig(
        name="moondream3-0.5b-q8",
        version="3.0",
        file_size_mb=700,
        download_url="https://huggingface.co/vikhyatk/moondream3/resolve/main/moondream3-0.5b-q8_0.gguf",
        sha256_hash="",
        description="Moondream3 0.5B Q8量化，精度更高，约1.5GB显存",
    ),
    "moondream3-9b-q4": ModelConfig(
        name="moondream3-9b-q4",
        version="3.0",
        file_size_mb=6144,
        download_url="https://huggingface.co/vikhyatk/moondream3/resolve/main/moondream3-q4_k_m.gguf",
        sha256_hash="",
        description="Moondream3 9B MoE Q4量化，高精度版，约7GB显存",
    ),

    # ========== 备选模型 ==========
    "minicpm-v-2_6-q4": ModelConfig(
        name="minicpm-v-2_6-q4",
        version="2.6",
        file_size_mb=4096,
        download_url="https://huggingface.co/openbmb/MiniCPM-V-2_6-gguf/resolve/main/ggml-model-Q4_K_M.gguf",
        sha256_hash="",
        description="MiniCPM-V 2.6 Q4，中文OCR更强，约5GB显存",
    ),
}

# 默认模型
DEFAULT_MODEL = "moondream3-0.5b-q4"

# 模型本地存储目录名
MODEL_DIR_NAME = "models"

# 支持的图片格式
SUPPORTED_IMAGE_FORMATS = ["png", "jpg", "jpeg", "webp"]

# 默认推理参数
DEFAULT_INFERENCE_PARAMS = {
    "temperature": 0.0,
    "max_tokens": 200,
    "top_p": 1.0,
    "repeat_penalty": 1.1,
}
