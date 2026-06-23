from __future__ import annotations

import urllib.parse
import xml.etree.ElementTree as ET
from typing import List

from src.core.state import PaperMetadata
from src.tools.http import fetch_bytes
from src.utils.error_handler import retry


ARXIV_API = "https://export.arxiv.org/api/query"
ATOM = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


class ArxivSearchTool:
    name = "arxiv_search"

    def __init__(self, timeout: int = 20, max_retries: int = 2) -> None:
        self.timeout = timeout
        self.max_retries = max_retries

    def search(self, query: str, max_results: int = 5) -> List[PaperMetadata]:
        return retry(self.max_retries, 1.0)(self._search)(query, max_results)

    def _search(self, query: str, max_results: int) -> List[PaperMetadata]:
        params = urllib.parse.urlencode(
            {
                "search_query": "all:{}".format(query),
                "start": 0,
                "max_results": max_results,
                "sortBy": "relevance",
                "sortOrder": "descending",
            }
        )
        root = ET.fromstring(fetch_bytes("{}?{}".format(ARXIV_API, params), self.timeout))
        papers: List[PaperMetadata] = []
        for entry in root.findall("atom:entry", ATOM):
            published = _text(entry, "atom:published")
            url = _text(entry, "atom:id")
            papers.append(
                {
                    "paper_id": url.rsplit("/", 1)[-1],
                    "title": _clean(_text(entry, "atom:title")),
                    "authors": [
                        _text(author, "atom:name")
                        for author in entry.findall("atom:author", ATOM)
                    ],
                    "year": int(published[:4]) if published[:4].isdigit() else None,
                    "venue": "arXiv",
                    "citation_count": 0,
                    "abstract": _clean(_text(entry, "atom:summary")),
                    "url": url,
                    "source": "arxiv",
                }
            )
        return papers


def _text(node: ET.Element, path: str) -> str:
    child = node.find(path, ATOM)
    return child.text.strip() if child is not None and child.text else ""


def _clean(value: str) -> str:
    return " ".join(value.split())

