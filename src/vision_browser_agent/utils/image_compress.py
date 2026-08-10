"""
图片压缩工具 - 降低模型推理负载，减少显存占用
"""
import io
import base64
from PIL import Image
from typing import Tuple


def compress_screenshot(
    image_bytes: bytes,
    max_long_edge: int = 1280,
    quality: int = 85,
) -> Tuple[bytes, float]:
    """
    压缩截图：等比缩放 + 质量压缩
    :param image_bytes: 原始PNG字节流
    :param max_long_edge: 长边最大像素
    :param quality: JPEG质量 0-100
    :return: (压缩后图片字节, 缩放比例)
    """
    img = Image.open(io.BytesIO(image_bytes))
    width, height = img.size

    # 计算缩放比例
    long_edge = max(width, height)
    if long_edge <= max_long_edge:
        scale = 1.0
    else:
        scale = max_long_edge / long_edge
        new_width = int(width * scale)
        new_height = int(height * scale)
        img = img.resize((new_width, new_height), Image.LANCZOS)

    # 转JPEG压缩
    output = io.BytesIO()
    if img.mode == "RGBA":
        img = img.convert("RGB")
    img.save(output, format="JPEG", quality=quality, optimize=True)
    compressed_bytes = output.getvalue()

    return compressed_bytes, scale


def image_bytes_to_base64(image_bytes: bytes) -> str:
    """图片字节流转base64"""
    return base64.b64encode(image_bytes).decode("utf-8")


def get_image_size(image_bytes: bytes) -> Tuple[int, int]:
    """获取图片尺寸"""
    img = Image.open(io.BytesIO(image_bytes))
    return img.size
