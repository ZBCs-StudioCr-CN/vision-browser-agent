"""
最简点击测试 - 验证纯视觉Agent是否正常工作
测试目标：打开百度，点击搜索框，输入文字
"""
from vision_browser_agent import VisualBrowserAgent


def main():
    print("=== 纯视觉浏览器Agent 测试 ===")
    print("模式: 本地内置 Moondream3（自动下载）")
    print()

    # 自动模式：优先本地GGUF推理，本地不可用则尝试远程
    agent = VisualBrowserAgent(
        vision_mode="auto",  # auto/local/remote
        model_name="moondream3-0.5b-q4",  # 默认模型，自动下载
        headless=False,
        viewport_width=1280,
        viewport_height=800,
        enable_human_mouse=True,
        max_steps=20,
    )

    try:
        result = agent.run_task(
            url="https://www.baidu.com",
            task_prompt="在百度搜索框中输入'Hello World'，然后点击搜索按钮",
        )

        print(f"\n结果: {'成功' if result['success'] else '未完成'}")
        print(f"步数: {result['steps']}")
        print(f"视觉模式: {result['vision_mode']}")

    finally:
        input("\n按回车键关闭浏览器...")
        agent.close()


if __name__ == "__main__":
    main()
