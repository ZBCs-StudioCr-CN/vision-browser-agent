"""
Vision Browser Agent 命令行工具
用法：
    vba --help
    vba run --url https://example.com --task "点击登录按钮"
    vba model list
    vba model download moondream3-0.5b-q4
"""
import argparse
import sys
import os


def cmd_run(args):
    """运行任务"""
    from vision_browser_agent import VisualBrowserAgent

    agent = VisualBrowserAgent(
        vision_mode=args.mode,
        model_name=args.model,
        headless=args.headless,
        enable_human_mouse=not args.no_human_mouse,
        max_steps=args.max_steps,
    )

    try:
        result = agent.run_task(args.url, args.task)
        print(f"\n任务完成: {'成功' if result['success'] else '失败'}")
        print(f"执行步数: {result['steps']}")
        if result.get("error"):
            print(f"错误: {result['error']}")
    finally:
        if not args.keep_open:
            agent.close()
        else:
            input("\n按回车键关闭浏览器...")
            agent.close()


def cmd_model_list(args):
    """列出支持的模型"""
    from vision_browser_agent.model import ModelManager

    mm = ModelManager()
    models = mm.list_supported_models()

    print("\n支持的模型列表：")
    print("-" * 80)
    for m in models:
        status = "✓ 已下载" if m["downloaded"] else "  未下载"
        rec = " [推荐]" if m["recommended"] else ""
        print(f"  {m['name']:<25} {m['size_mb']:>6}MB  {status}{rec}")
        print(f"    {m['description']}")
    print("-" * 80)


def cmd_model_download(args):
    """下载模型"""
    from vision_browser_agent.model import ModelManager

    mm = ModelManager()
    try:
        path = mm.download_model(args.model_name)
        print(f"\n下载完成: {path}")
    except Exception as e:
        print(f"\n下载失败: {e}")
        sys.exit(1)


def cmd_model_info(args):
    """查看模型信息"""
    from vision_browser_agent.model import ModelManager

    mm = ModelManager()
    config = mm.get_model_config(args.model_name)
    if not config:
        print(f"未知模型: {args.model_name}")
        sys.exit(1)

    print(f"\n模型信息: {config.name}")
    print(f"  版本: {config.version}")
    print(f"  大小: {config.file_size_mb} MB")
    print(f"  下载地址: {config.download_url}")
    print(f"  描述: {config.description}")
    print(f"  已下载: {'是' if mm.is_model_downloaded(args.model_name) else '否'}")


def cmd_version(args):
    """显示版本"""
    from vision_browser_agent import __version__
    print(f"Vision Browser Agent v{__version__}")


def main():
    parser = argparse.ArgumentParser(
        prog="vba",
        description="Vision Browser Agent - 纯视觉驱动浏览器自动化框架",
    )
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # ---------- run 命令 ----------
    run_parser = subparsers.add_parser("run", help="运行自动化任务")
    run_parser.add_argument("--url", required=True, help="目标URL")
    run_parser.add_argument("--task", required=True, help="任务描述")
    run_parser.add_argument("--mode", default="auto", choices=["auto", "local", "remote"],
                           help="视觉模式 (默认: auto)")
    run_parser.add_argument("--model", default="moondream3-0.5b-q4",
                           help="本地模型名称 (默认: moondream3-0.5b-q4)")
    run_parser.add_argument("--headless", action="store_true", help="无头模式")
    run_parser.add_argument("--no-human-mouse", action="store_true",
                           help="禁用拟人鼠标")
    run_parser.add_argument("--max-steps", type=int, default=50,
                           help="最大执行步数 (默认: 50)")
    run_parser.add_argument("--keep-open", action="store_true",
                           help="任务完成后保持浏览器打开")
    run_parser.set_defaults(func=cmd_run)

    # ---------- model 命令组 ----------
    model_parser = subparsers.add_parser("model", help="模型管理")
    model_subparsers = model_parser.add_subparsers(dest="model_command")

    # model list
    list_parser = model_subparsers.add_parser("list", help="列出所有支持的模型")
    list_parser.set_defaults(func=cmd_model_list)

    # model download
    download_parser = model_subparsers.add_parser("download", help="下载模型")
    download_parser.add_argument("model_name", help="模型名称")
    download_parser.set_defaults(func=cmd_model_download)

    # model info
    info_parser = model_subparsers.add_parser("info", help="查看模型信息")
    info_parser.add_argument("model_name", help="模型名称")
    info_parser.set_defaults(func=cmd_model_info)

    # ---------- version 命令 ----------
    version_parser = subparsers.add_parser("version", help="显示版本")
    version_parser.set_defaults(func=cmd_version)

    # 解析参数
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    if hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
