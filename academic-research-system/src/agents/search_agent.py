from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, Iterable, List, Sequence

from src.core.state import PaperMetadata, WebResult
from src.utils.logger import get_logger


logger = get_logger(__name__)


class SearchAgent:
    def __init__(self, tools: Sequence[Any], max_results_per_source: int = 5) -> None:
        self.tools = list(tools)
        self.max_results_per_source = max_results_per_source
        self.events: List[Dict[str, Any]] = []
        self.web_results: List[WebResult] = []

    def search(
        self, topic: str, enabled_tools: Sequence[str] = ()
    ) -> List[PaperMetadata]:
        papers: List[PaperMetadata] = []
        self.events = []
        self.web_results = []
        selected = [
            tool for tool in self.tools if not enabled_tools or tool.name in enabled_tools
        ]
        if enabled_tools == []:
            return []
        with ThreadPoolExecutor(max_workers=max(1, len(selected))) as executor:
            futures = {
                executor.submit(tool.search, topic, self.max_results_per_source): tool
                for tool in selected
            }
            for future in as_completed(futures):
                tool = futures[future]
                try:
                    result = future.result()
                    if tool.name == "tavily_search":
                        self.web_results.extend(_normalize_web_results(result))
                    else:
                        papers.extend(result)
                    self.events.append(
                        {"tool": tool.name, "status": "success", "result_count": len(result)}
                    )
                except Exception as error:
                    logger.warning("Search tool %s failed: %s", tool.name, error)
                    self.events.append(
                        {"tool": tool.name, "status": "failed", "error": str(error)}
                    )
        return _deduplicate(papers)


def _normalize_web_results(results: Iterable[Dict[str, Any]]) -> List[WebResult]:
    return [
        {
            "title": str(item.get("title") or "Untitled"),
            "url": str(item.get("url") or ""),
            "content": str(item.get("content") or ""),
            "relevance_score": float(item.get("score") or 0.0),
            "source": "tavily",
        }
        for item in results
    ]


def _deduplicate(papers: Iterable[PaperMetadata]) -> List[PaperMetadata]:
    by_title: Dict[str, PaperMetadata] = {}
    for paper in papers:
        key = re.sub(r"[^a-z0-9\u4e00-\u9fff]", "", paper.get("title", "").lower())
        if not key:
            continue
        previous = by_title.get(key)
        if previous is None or _quality(paper) > _quality(previous):
            by_title[key] = paper
    return sorted(
        by_title.values(),
        key=lambda item: (bool(item.get("abstract")), item.get("citation_count", 0)),
        reverse=True,
    )


def _quality(paper: PaperMetadata) -> int:
    return len(paper.get("abstract", "")) + min(paper.get("citation_count", 0), 1000)
