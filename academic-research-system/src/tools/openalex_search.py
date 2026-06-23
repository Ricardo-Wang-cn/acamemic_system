from __future__ import annotations

import urllib.parse
from typing import Any, Dict, List

from src.core.state import PaperMetadata
from src.tools.http import fetch_json
from src.utils.error_handler import retry


OPENALEX_API = "https://api.openalex.org/works"


class OpenAlexSearchTool:
    """Search scholarly works through OpenAlex without an API key."""

    name = "openalex_search"

    def __init__(self, timeout: int = 20, max_retries: int = 2) -> None:
        self.timeout = timeout
        self.max_retries = max_retries

    def search(self, query: str, max_results: int = 5) -> List[PaperMetadata]:
        return retry(self.max_retries, 1.0)(self._search)(query, max_results)

    def _search(self, query: str, max_results: int) -> List[PaperMetadata]:
        params = urllib.parse.urlencode(
            {
                "search": query,
                "per-page": min(max_results, 100),
                "select": (
                    "id,display_name,publication_year,primary_location,"
                    "best_oa_location,doi,cited_by_count,abstract_inverted_index,authorships"
                ),
            }
        )
        payload = fetch_json("{}?{}".format(OPENALEX_API, params), self.timeout)
        return [_normalize_work(item) for item in payload.get("results", [])]


def _normalize_work(item: Dict[str, Any]) -> PaperMetadata:
    primary = item.get("primary_location") or {}
    source = primary.get("source") or {}
    best_oa = item.get("best_oa_location") or {}
    openalex_id = str(item.get("id") or "")
    return {
        "paper_id": openalex_id.rsplit("/", 1)[-1],
        "title": str(item.get("display_name") or "Untitled"),
        "authors": [
            str((authorship.get("author") or {}).get("display_name") or "")
            for authorship in item.get("authorships") or []
            if (authorship.get("author") or {}).get("display_name")
        ],
        "year": item.get("publication_year"),
        "venue": str(source.get("display_name") or ""),
        "citation_count": int(item.get("cited_by_count") or 0),
        "abstract": _restore_abstract(item.get("abstract_inverted_index")),
        "url": str(
            best_oa.get("landing_page_url")
            or primary.get("landing_page_url")
            or item.get("doi")
            or openalex_id
        ),
        "source": "openalex",
    }


def _restore_abstract(inverted_index: Any) -> str:
    if not isinstance(inverted_index, dict):
        return ""
    positioned_words = []
    for word, positions in inverted_index.items():
        if not isinstance(positions, list):
            continue
        for position in positions:
            if isinstance(position, int):
                positioned_words.append((position, str(word)))
    return " ".join(word for _, word in sorted(positioned_words))
