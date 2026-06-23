from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any, Dict, List

from src.tools.http import USER_AGENT
from src.utils.error_handler import ToolError


class TavilySearchTool:
    name = "tavily_search"

    def __init__(self, api_key: str, timeout: int = 20) -> None:
        self.api_key = api_key
        self.timeout = timeout

    def search(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        if not self.api_key:
            raise ToolError("TAVILY_API_KEY is not configured")
        body = json.dumps(
            {
                "api_key": self.api_key,
                "query": query,
                "max_results": max_results,
                "search_depth": "basic",
            }
        ).encode("utf-8")
        request = urllib.request.Request(
            "https://api.tavily.com/search",
            data=body,
            headers={"Content-Type": "application/json", "User-Agent": USER_AGENT},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8")).get("results", [])
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as error:
            raise ToolError("Tavily request failed: {}".format(error)) from error

