from __future__ import annotations

import urllib.parse
from typing import List

from src.core.state import PaperMetadata
from src.tools.http import fetch_json
from src.utils.error_handler import retry


S2_API = "https://api.semanticscholar.org/graph/v1/paper/search"


class SemanticScholarSearchTool:
    name = "semantic_scholar_search"

    def __init__(self, api_key: str = "", timeout: int = 20, max_retries: int = 2) -> None:
        self.api_key = api_key
        self.timeout = timeout
        self.max_retries = max_retries

    def search(self, query: str, max_results: int = 5) -> List[PaperMetadata]:
        return retry(self.max_retries, 1.0)(self._search)(query, max_results)

    def _search(self, query: str, max_results: int) -> List[PaperMetadata]:
        fields = "paperId,title,authors,year,venue,citationCount,abstract,url,externalIds"
        params = urllib.parse.urlencode(
            {"query": query, "limit": min(max_results, 100), "fields": fields}
        )
        headers = {"x-api-key": self.api_key} if self.api_key else {}
        payload = fetch_json("{}?{}".format(S2_API, params), self.timeout, headers)
        papers: List[PaperMetadata] = []
        for item in payload.get("data", []):
            url = item.get("url") or (
                "https://www.semanticscholar.org/paper/{}".format(item.get("paperId", ""))
            )
            papers.append(
                {
                    "paper_id": item.get("paperId", ""),
                    "title": item.get("title") or "Untitled",
                    "authors": [author.get("name", "") for author in item.get("authors", [])],
                    "year": item.get("year"),
                    "venue": item.get("venue") or "",
                    "citation_count": item.get("citationCount") or 0,
                    "abstract": item.get("abstract") or "",
                    "url": url,
                    "source": "semantic_scholar",
                }
            )
        return papers
