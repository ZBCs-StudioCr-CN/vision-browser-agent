"""
小红书图文发布 - 纯视觉自动化示例
内置 Moondream3 本地推理，无需安装 Ollama
"""
from vision_browser_agent import VisualBrowserAgent


def main():
    # 配置Agent
    agent = VisualBrowserAgent(
        # 视觉模式：本地内置推理
        vision_mode="local",
        model_name="moondream3-0.5b-q4",
        # 浏览器配置
        headless=False,
        viewport_width=1280,
        viewport_height=800,
        # user_data_dir="./chrome_data",  # 取消注释保留登录态
        # 风控配置
        enable_human_mouse=True,
        mouse_speed_factor=1.0,
        min_action_delay=0.3,
        max_action_delay=1.0,
        # 最大步数
        max_steps=80,
    )

    try:
        # 执行任务
        result = agent.run_task(
            url="https://www.xiaohongshu.com/",
            task_prompt="""
你要完成小红书图文发布任务：
1. 找到并点击底部的加号发布按钮
2. 点击上传图片/从相册选择按钮
3. 选择一张图片上传
4. 点击下一步按钮
5. 在标题输入框输入：今天的分享
6. 在正文输入框输入：今天天气真好，出来走走
7. 添加话题标签：#日常 #生活记录
8. 最后点击发布按钮
9. 发布成功后任务完成
""",
        )

        print("\n" + "=" * 50)
        print(f"任务结果: {'成功' if result['success'] else '失败'}")
        print(f"执行步数: {result['steps']}")
        print(f"视觉模式: {result['vision_mode']}")
        if result.get("error"):
            print(f"错误信息: {result['error']}")
        print("=" * 50)

    finally:
        agent.close()


if __name__ == "__main__":
    main()
