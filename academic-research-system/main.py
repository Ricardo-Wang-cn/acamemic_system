from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from src.core.config import AppConfig
from src.core.graph import build_pipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Multi-Agent 学术文献调研系统 MVP"
    )
    parser.add_argument("topic", nargs="?", help="学术研究话题；省略后将在终端交互输入")
    parser.add_argument("--config", default=str(PROJECT_DIR / "config.yaml"))
    parser.add_argument("--offline", action="store_true", help="跳过在线学术搜索")
    parser.add_argument(
        "--no-local-model", action="store_true", help="禁用本地模型并显式使用规则兜底"
    )
    parser.add_argument(
        "--strict-model", action="store_true", help="本地模型失败时不允许规则兜底"
    )
    parser.add_argument("--no-api", action="store_true", help="禁用 API Planner 和 API Writer")
    parser.add_argument(
        "--strict-api", action="store_true", help="API 调用失败时不允许模板降级"
    )
    parser.add_argument("--rebuild-index", action="store_true")
    parser.add_argument("--max-papers", type=int, default=None)
    parser.add_argument("--json-state", action="store_true", help="打印流水线状态 JSON")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    topic = args.topic
    if not topic:
        try:
            topic = input("请输入你想调研的学术问题：").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n已取消。")
            return 130
        if not topic:
            print("研究问题不能为空。")
            return 2
    config = AppConfig.load(args.config)
    if args.no_local_model:
        config.model.enabled = False
    if args.strict_model:
        config.model.allow_fallback = False
    if args.no_api:
        config.api.enabled = False
    if args.strict_api:
        config.api.allow_fallback = False
    if args.max_papers is not None:
        config.max_papers_to_analyze = max(0, args.max_papers)
    pipeline = build_pipeline(config)
    state = pipeline.run(topic, offline=args.offline, rebuild_index=args.rebuild_index)
    if args.json_state:
        print(json.dumps(state.to_dict(), ensure_ascii=False, indent=2))
    print("状态：{}".format(state.status))
    print("论文：{}；分析：{}；告警：{}".format(
        len(state.papers), len(state.paper_analyses), len(state.errors)
    ))
    if state.final_report_path:
        print("报告：{}".format(state.final_report_path))
    return 0 if state.status == "done" else 1


if __name__ == "__main__":
    raise SystemExit(main())
