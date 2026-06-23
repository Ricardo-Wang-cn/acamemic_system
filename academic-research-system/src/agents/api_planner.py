from __future__ import annotations

from typing import Any, Dict

from src.agents.analysis_agent import extract_json
from src.models.api_client import OpenAICompatibleClient


class APIPlannerAgent:
    """Use the remote API model for intent normalization and search planning."""

    def __init__(
        self,
        client: OpenAICompatibleClient,
        enabled: bool = True,
        allow_fallback: bool = True,
        max_tokens: int = 500,
        temperature: float = 0.2,
    ) -> None:
        self.client = client
        self.enabled = enabled
        self.allow_fallback = allow_fallback
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.last_backend = "not_invoked"
        self.last_error = ""

    def plan(self, user_query: str) -> Dict[str, Any]:
        self.last_error = ""
        if self.enabled:
            try:
                messages = [
                    {
                        "role": "system",
                        "content": (
                            "你是学术调研系统的 Orchestrator Agent。将用户问题转换为检索计划。"
                            "只输出一行完整 JSON，禁止 Markdown、解释和编造论文。"
                        ),
                    },
                    {
                        "role": "user",
                        "content": (
                            "用户问题：{}\n输出字段：research_topic（标准化中文主题）、"
                            "search_query（适合 arXiv/OpenAlex 的英文检索词）、"
                            "focus_areas（3个分析角度的字符串数组）。"
                        ).format(user_query),
                    },
                ]
                raw = ""
                for attempt in range(2):
                    raw = self.client.chat(
                        messages,
                        temperature=self.temperature if attempt == 0 else 0.0,
                        max_tokens=max(self.max_tokens, 1000),
                        # Prompt-constrained JSON is more compatible with third-party
                        # DeepSeek endpoints than requiring response_format support.
                        json_output=False,
                    )
                    try:
                        plan = self._validate(extract_json(raw), user_query)
                        break
                    except ValueError as error:
                        if attempt == 1:
                            raise ValueError(
                                "Planner JSON invalid after correction: {}; output prefix={!r}".format(
                                    error, raw[:800]
                                )
                            ) from error
                        messages.extend(
                            [
                                {"role": "assistant", "content": raw[:2000]},
                                {
                                    "role": "user",
                                    "content": (
                                        "上述 JSON 无法解析：{}。请重新输出一行完整 JSON，"
                                        "不要添加任何其他文字。"
                                    ).format(error),
                                },
                            ]
                        )
                self.last_backend = "api:{}".format(self.client.model)
                return plan
            except Exception as error:
                self.last_error = str(error)
                if not self.allow_fallback:
                    raise
        self.last_backend = "deterministic_fallback"
        return {
            "research_topic": " ".join(user_query.strip().split()),
            "search_query": " ".join(user_query.strip().split()),
            "focus_areas": ["核心方法", "实验结果", "局限与未来方向"],
        }

    @staticmethod
    def _validate(data: Dict[str, Any], original: str) -> Dict[str, Any]:
        topic = str(data.get("research_topic") or original).strip()
        query = str(data.get("search_query") or topic).strip()
        focus = data.get("focus_areas") or []
        if not isinstance(focus, list):
            focus = [str(focus)]
        if not topic or not query:
            raise ValueError("API planner returned an empty topic or search query")
        return {
            "research_topic": topic,
            "search_query": query,
            "focus_areas": [str(item) for item in focus[:5]],
        }
