"""
Windows DPI 缩放检测与坐标换算
解决高分屏125%/150%缩放导致截图坐标与鼠标坐标不匹配的问题
"""
import os
import sys
from typing import Tuple


def detect_windows_dpi_scale() -> float:
    """
    自动检测Windows系统DPI缩放系数
    :return: 缩放系数，如 1.0, 1.25, 1.5
    """
    if sys.platform != "win32":
        return 1.0

    try:
        import ctypes
        user32 = ctypes.windll.user32
        user32.SetProcessDPIAware()
        hdc = user32.GetDC(0)
        dpi = ctypes.windll.gdi32.GetDeviceCaps(hdc, 88)  # LOGPIXELSX
        user32.ReleaseDC(0, hdc)
        scale = dpi / 96.0
        return round(scale, 2)
    except Exception:
        return 1.0


def convert_screenshot_to_screen_coords(
    screenshot_x: int,
    screenshot_y: int,
    scale_factor: float = 1.0,
    browser_offset_x: int = 0,
    browser_offset_y: int = 0,
) -> Tuple[int, int]:
    """
    截图坐标 -> 屏幕物理坐标换算
    :param screenshot_x: 截图上的x坐标
    :param screenshot_y: 截图上的y坐标
    :param scale_factor: DPI缩放系数
    :param browser_offset_x: 浏览器窗口左上角x偏移
    :param browser_offset_y: 浏览器窗口左上角y偏移
    :return: (屏幕x, 屏幕y)
    """
    screen_x = int(screenshot_x / scale_factor) + browser_offset_x
    screen_y = int(screenshot_y / scale_factor) + browser_offset_y
    return screen_x, screen_y


def convert_screen_to_screenshot_coords(
    screen_x: int,
    screen_y: int,
    scale_factor: float = 1.0,
    browser_offset_x: int = 0,
    browser_offset_y: int = 0,
) -> Tuple[int, int]:
    """
    屏幕物理坐标 -> 截图坐标换算（反向）
    """
    screenshot_x = int((screen_x - browser_offset_x) * scale_factor)
    screenshot_y = int((screen_y - browser_offset_y) * scale_factor)
    return screenshot_x, screenshot_y
