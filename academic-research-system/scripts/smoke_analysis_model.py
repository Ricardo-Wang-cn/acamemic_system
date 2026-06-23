"""Load the merged Qwen model and verify one structured analysis response."""

import argparse
import json
import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from src.agents.analysis_agent import AnalysisAgent
from src.core.config import AppConfig


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=str(PROJECT_DIR / "config.yaml"))
    parser.add_argument("--device", default=None, choices=["cpu", "mps", "cuda"])
    args = parser.parse_args()
    config = AppConfig.load(args.config)
    agent = AnalysisAgent(
        config.model.path,
        enabled=True,
        allow_fallback=False,
        device=args.device or config.model.device,
        max_new_tokens=config.model.max_new_tokens,
        temperature=0.0,
    )
    paper = {
        "title": "Attention Is All You Need",
        "authors": ["Ashish Vaswani et al."],
        "year": 2017,
        "abstract": (
            "The dominant sequence transduction models are based on complex recurrent or "
            "convolutional neural networks. We propose the Transformer, a model architecture "
            "based solely on attention mechanisms."
        ),
        "url": "https://arxiv.org/abs/1706.03762",
        "source": "smoke_test",
    }
    result = agent.analyze(paper, "Multi-Agent 学术文献调研系统")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result.get("analysis_backend") != "qwen2.5-1.5b-paper-analysis-merged":
        raise RuntimeError("Fine-tuned model was not used")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

