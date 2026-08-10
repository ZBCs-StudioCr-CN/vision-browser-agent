"""
浏览器截图采集模块
纯视觉驱动：只截图，不做任何DOM解析
"""
import io
from PIL import Image
from playwright.sync_api import sync_playwright, Browser, Page, BrowserContext
from typing import Optional, Tuple


class BrowserCapture:
    """浏览器截图管理器，纯视觉模式下唯一的页面感知入口"""

    def __init__(
        self,
        headless: bool = False,
        viewport_width: int = 1280,
        viewport_height: int = 800,
        user_data_dir: Optional[str] = None,
        chrome_path: Optional[str] = None,
    ):
        """
        初始化浏览器
        :param headless: 是否无头模式
        :param viewport_width: 视口宽度
        :param viewport_height: 视口高度
        :param user_data_dir: 用户数据目录（保留Cookie登录态）
        :param chrome_path: Chrome可执行文件路径
        """
        self.headless = headless
        self.viewport_width = viewport_width
        self.viewport_height = viewport_height
        self.user_data_dir = user_data_dir
        self.chrome_path = chrome_path
        self._playwright = None
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None
        self._page: Optional[Page] = None

    def start(self):
        """启动浏览器"""
        self._playwright = sync_playwright().start()

        launch_args = {
            "headless": self.headless,
            "args": [
                "--disable-blink-features=AutomationControlled",
                "--start-maximized",
            ],
        }
        if self.chrome_path:
            launch_args["executable_path"] = self.chrome_path

        if self.user_data_dir:
            # 持久化上下文，保留登录态
            self._context = self._playwright.chromium.launch_persistent_context(
                user_data_dir=self.user_data_dir,
                viewport={"width": self.viewport_width, "height": self.viewport_height},
                **launch_args,
            )
            self._page = self._context.pages[0] if self._context.pages else self._context.new_page()
        else:
            self._browser = self._playwright.chromium.launch(**launch_args)
            self._context = self._browser.new_context(
                viewport={"width": self.viewport_width, "height": self.viewport_height},
            )
            self._page = self._context.new_page()

        # 注入反检测脚本
        self._inject_anti_detection()

    def _inject_anti_detection(self):
        """注入反自动化检测脚本"""
        if self._page:
            self._page.add_init_script(
                """
                Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
                Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3] });
                Object.defineProperty(navigator, 'languages', { get: () => ['zh-CN', 'zh', 'en'] });
                window.chrome = { runtime: {} };
                """
            )

    def navigate(self, url: str):
        """打开指定URL"""
        if self._page:
            self._page.goto(url, wait_until="domcontentloaded", timeout=30000)
            self._page.wait_for_timeout(1000)

    def capture_screenshot_bytes(self) -> bytes:
        """截取当前页面，返回PNG字节流"""
        if self._page is None:
            raise RuntimeError("Browser not started")
        return self._page.screenshot(type="png", full_page=False)

    def capture_screenshot_pil(self) -> Image.Image:
        """截取当前页面，返回PIL Image对象"""
        img_bytes = self.capture_screenshot_bytes()
        return Image.open(io.BytesIO(img_bytes))

    def get_viewport_size(self) -> Tuple[int, int]:
        """获取视口尺寸"""
        return self.viewport_width, self.viewport_height

    def wait_for_load(self, timeout: int = 3000):
        """等待页面加载"""
        if self._page:
            try:
                self._page.wait_for_load_state("networkidle", timeout=timeout)
            except Exception:
                pass

    def wait(self, ms: int = 1000):
        """等待指定毫秒"""
        if self._page:
            self._page.wait_for_timeout(ms)

    def get_page(self):
        """获取Playwright Page对象"""
        return self._page

    def close(self):
        """关闭浏览器"""
        try:
            if self._context:
                self._context.close()
            if self._browser:
                self._browser.close()
            if self._playwright:
                self._playwright.stop()
        except Exception:
            pass
