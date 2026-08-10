"""
模型管理器
负责：自动下载模型、校验、查找本地模型、模型路径管理
"""
import os
import sys
import hashlib
from pathlib import Path
from typing import Optional, List
from urllib.request import urlretrieve
from urllib.error import URLError

from .model_config import MODEL_REGISTRY, DEFAULT_MODEL, MODEL_DIR_NAME, ModelConfig


class ModelManager:
    """模型下载与管理"""

    def __init__(self, model_dir: Optional[str] = None):
        """
        初始化模型管理器
        :param model_dir: 模型存储目录，默认项目内models文件夹
        """
        if model_dir:
            self.model_dir = Path(model_dir)
        else:
            # 默认在项目根目录的 models 文件夹
            self.model_dir = Path(__file__).parent.parent.parent.parent / MODEL_DIR_NAME

        self.model_dir.mkdir(parents=True, exist_ok=True)

    def get_model_path(self, model_name: str = DEFAULT_MODEL) -> Optional[str]:
        """
        获取本地模型路径，如果不存在返回None
        :param model_name: 模型名称
        :return: 模型文件路径，不存在返回None
        """
        if model_name not in MODEL_REGISTRY:
            # 尝试直接作为文件名查找
            direct_path = self.model_dir / model_name
            if direct_path.exists():
                return str(direct_path)
            return None

        config = MODEL_REGISTRY[model_name]
        # 从URL提取文件名
        filename = config.download_url.split("/")[-1]
        model_path = self.model_dir / filename

        if model_path.exists():
            # 校验文件大小
            actual_size = model_path.stat().st_size
            expected_size = config.file_size_mb * 1024 * 1024
            # 允许10%误差
            if abs(actual_size - expected_size) / expected_size < 0.1:
                return str(model_path)

        return None

    def is_model_downloaded(self, model_name: str = DEFAULT_MODEL) -> bool:
        """检查模型是否已下载"""
        return self.get_model_path(model_name) is not None

    def download_model(
        self,
        model_name: str = DEFAULT_MODEL,
        force: bool = False,
        progress_callback=None,
    ) -> str:
        """
        下载模型
        :param model_name: 模型名称
        :param force: 强制重新下载
        :param progress_callback: 进度回调函数 (downloaded_bytes, total_bytes)
        :return: 下载后的模型路径
        """
        if model_name not in MODEL_REGISTRY:
            raise ValueError(f"未知模型: {model_name}，可用模型: {list(MODEL_REGISTRY.keys())}")

        config = MODEL_REGISTRY[model_name]
        filename = config.download_url.split("/")[-1]
        model_path = self.model_dir / filename

        # 已存在且不强制下载
        if model_path.exists() and not force:
            actual_size = model_path.stat().st_size
            expected_size = config.file_size_mb * 1024 * 1024
            if abs(actual_size - expected_size) / expected_size < 0.1:
                print(f"[模型] {model_name} 已存在，跳过下载")
                return str(model_path)

        print(f"[模型] 开始下载 {model_name}...")
        print(f"[模型] 大小: {config.file_size_mb} MB")
        print(f"[模型] 保存到: {model_path}")

        # 下载进度回调
        def _progress(block_num, block_size, total_size):
            downloaded = block_num * block_size
            percent = min(100, downloaded * 100 / total_size)
            mb_downloaded = downloaded / 1024 / 1024
            mb_total = total_size / 1024 / 1024
            print(f"\r[下载] {percent:.1f}% ({mb_downloaded:.1f}MB / {mb_total:.1f}MB)", end="")
            if progress_callback:
                progress_callback(downloaded, total_size)

        try:
            urlretrieve(config.download_url, str(model_path), _progress)
            print(f"\n[模型] 下载完成: {model_name}")
            return str(model_path)
        except URLError as e:
            print(f"\n[错误] 下载失败: {e}")
            print(f"[提示] 请检查网络连接，或手动下载模型放到 {self.model_dir} 目录")
            print(f"[提示] 下载地址: {config.download_url}")
            if model_path.exists():
                model_path.unlink()
            raise

    def list_available_models(self) -> List[str]:
        """列出所有已下载的模型"""
        models = []
        for f in self.model_dir.iterdir():
            if f.suffix.lower() in [".gguf", ".bin"]:
                models.append(f.name)
        return models

    def list_supported_models(self) -> List[dict]:
        """列出所有支持的模型信息"""
        result = []
        for name, config in MODEL_REGISTRY.items():
            result.append({
                "name": name,
                "size_mb": config.file_size_mb,
                "description": config.description,
                "recommended": config.recommended,
                "downloaded": self.is_model_downloaded(name),
            })
        return result

    def get_model_config(self, model_name: str) -> Optional[ModelConfig]:
        """获取模型配置"""
        return MODEL_REGISTRY.get(model_name)

    def ensure_model(self, model_name: str = DEFAULT_MODEL) -> str:
        """
        确保模型存在，不存在则自动下载
        :param model_name: 模型名称
        :return: 模型路径
        """
        path = self.get_model_path(model_name)
        if path:
            return path
        return self.download_model(model_name)
