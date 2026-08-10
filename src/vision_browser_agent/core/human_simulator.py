"""
拟人鼠标模拟器 - 贝塞尔曲线轨迹 + 变速 + 终点抖动
完全替代 Playwright 原生直线移动，对抗网页风控
"""
import random
import time
import math
from typing import Tuple, Optional


class HumanMouseSimulator:
    """自然人鼠标行为模拟器"""

    def __init__(
        self,
        page=None,
        speed_factor: float = 1.0,
        min_click_delay: float = 0.05,
        max_click_delay: float = 0.13,
        min_action_pause: float = 0.2,
        max_action_pause: float = 0.8,
        jitter_pixels: int = 3,
    ):
        """
        初始化拟人鼠标
        :param page: Playwright Page 对象（浏览器内模式）
        :param speed_factor: 速度系数，1=正常，0.5=慢，2=快
        :param min_click_delay: 最小按下时长(秒)
        :param max_click_delay: 最大按下时长(秒)
        :param min_action_pause: 动作间最小停顿(秒)
        :param max_action_pause: 动作间最大停顿(秒)
        :param jitter_pixels: 终点抖动像素范围
        """
        self.page = page
        self.speed_factor = speed_factor
        self.min_click_delay = min_click_delay
        self.max_click_delay = max_click_delay
        self.min_action_pause = min_action_pause
        self.max_action_pause = max_action_pause
        self.jitter_pixels = jitter_pixels
        self.current_x = 0
        self.current_y = 0

    def set_position(self, x: int, y: int):
        """设置当前鼠标位置（初始化用）"""
        self.current_x = x
        self.current_y = y

    def _generate_bezier_path(
        self,
        start_x: float,
        start_y: float,
        end_x: float,
        end_y: float,
        steps: Optional[int] = None,
    ) -> list:
        """
        生成二阶贝塞尔曲线路径点
        控制点随机偏移，模拟手腕自然摆动
        """
        distance = math.sqrt((end_x - start_x) ** 2 + (end_y - start_y) ** 2)

        # 根据距离自动计算步数
        if steps is None:
            steps = max(30, int(distance / 8))
            steps = min(steps, 120)

        # 随机生成控制点（模拟手腕摆动弧度）
        offset_x = random.uniform(-60, 60)
        offset_y = random.uniform(-60, 60)
        # 长距离加大弧度
        if distance > 300:
            offset_x *= 1.5
            offset_y *= 1.5

        ctrl_x = start_x + (end_x - start_x) * 0.5 + offset_x
        ctrl_y = start_y + (end_y - start_y) * 0.5 + offset_y

        points = []
        for i in range(steps + 1):
            t = i / steps
            # 二阶贝塞尔公式
            x = (1 - t) ** 2 * start_x + 2 * (1 - t) * t * ctrl_x + t**2 * end_x
            y = (1 - t) ** 2 * start_y + 2 * (1 - t) * t * ctrl_y + t**2 * end_y
            points.append((x, y))

        return points

    def _get_sleep_time(self, step_index: int, total_steps: int) -> float:
        """
        变速睡眠：起步慢 -> 中段加速 -> 终点减速
        模拟人手加速度曲线
        """
        t = step_index / total_steps
        # 钟形曲线：两端慢，中间快
        if t < 0.2:
            # 起步加速阶段
            speed = 0.3 + t * 3.5
        elif t > 0.8:
            # 终点减速阶段
            speed = 0.3 + (1 - t) * 3.5
        else:
            # 中段全速
            speed = 1.0

        base_sleep = 0.003 / self.speed_factor
        return base_sleep / speed

    def natural_move(self, target_x: int, target_y: int):
        """
        拟人移动鼠标到目标坐标
        贝塞尔曲线 + 变速 + 微小抖动
        """
        if self.page is None:
            self.current_x = target_x
            self.current_y = target_y
            return

        path = self._generate_bezier_path(
            self.current_x, self.current_y, target_x, target_y
        )
        total = len(path)

        for i, (px, py) in enumerate(path):
            # 路径上加入微小随机抖动
            jx = px + random.uniform(-0.5, 0.5)
            jy = py + random.uniform(-0.5, 0.5)
            self.page.mouse.move(jx, jy)
            time.sleep(self._get_sleep_time(i, total))

        self.current_x = target_x
        self.current_y = target_y

    def natural_click(self, x: int, y: int, button: str = "left"):
        """
        拟人点击：移动过去 -> 终点抖动 -> 随机时长按下
        """
        # 先移动到目标附近
        self.natural_move(x, y)

        # 终点微小抖动（模拟人手定位误差）
        jitter_x = random.randint(-self.jitter_pixels, self.jitter_pixels)
        jitter_y = random.randint(-self.jitter_pixels, self.jitter_pixels)
        click_x = x + jitter_x
        click_y = y + jitter_y

        # 微小移动到抖动位置
        if self.page:
            self.page.mouse.move(click_x, click_y)
            time.sleep(random.uniform(0.01, 0.03))

            # 按下
            self.page.mouse.down(button=button)
            # 随机按压时长
            time.sleep(random.uniform(self.min_click_delay, self.max_click_delay))
            # 抬起
            self.page.mouse.up(button=button)

        # 点击后随机停顿
        time.sleep(random.uniform(self.min_action_pause, self.max_action_pause))

    def natural_double_click(self, x: int, y: int):
        """拟人双击"""
        self.natural_move(x, y)
        jitter_x = random.randint(-self.jitter_pixels, self.jitter_pixels)
        jitter_y = random.randint(-self.jitter_pixels, self.jitter_pixels)
        click_x = x + jitter_x
        click_y = y + jitter_y

        if self.page:
            self.page.mouse.move(click_x, click_y)
            self.page.mouse.down()
            time.sleep(random.uniform(0.04, 0.08))
            self.page.mouse.up()
            # 双击间隔
            time.sleep(random.uniform(0.05, 0.12))
            self.page.mouse.down()
            time.sleep(random.uniform(0.04, 0.08))
            self.page.mouse.up()

        time.sleep(random.uniform(self.min_action_pause, self.max_action_pause))

    def natural_type(self, text: str, click_x: int = None, click_y: int = None):
        """
        拟人输入文字
        可选先点击输入框，再逐字输入带随机间隔
        """
        if click_x is not None and click_y is not None:
            self.natural_click(click_x, click_y)
            time.sleep(random.uniform(0.1, 0.3))

        if self.page and text:
            for char in text:
                self.page.keyboard.type(char, delay=0)
                # 随机打字间隔，模拟人手速度波动
                time.sleep(random.uniform(0.03, 0.12))

        time.sleep(random.uniform(self.min_action_pause, self.max_action_pause))

    def scroll_up(self, distance: int = None):
        """向上滚动，随机距离"""
        if distance is None:
            distance = random.randint(300, 600)
        if self.page:
            self.page.mouse.wheel(0, -distance)
        time.sleep(random.uniform(0.3, 0.7))

    def scroll_down(self, distance: int = None):
        """向下滚动，随机距离"""
        if distance is None:
            distance = random.randint(300, 600)
        if self.page:
            self.page.mouse.wheel(0, distance)
        time.sleep(random.uniform(0.3, 0.7))

    def random_pause(self, min_sec: float = 0.5, max_sec: float = 2.0):
        """随机停顿，模拟人思考"""
        time.sleep(random.uniform(min_sec, max_sec))
