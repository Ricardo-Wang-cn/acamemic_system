from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any, Dict, Mapping

from src.utils.error_handler import ToolError


USER_AGENT = "AcademicResearchSystem/0.1 (course-project)"


def fetch_bytes(
    url: str,
    timeout: int = 20,
    headers: Mapping[str, str] | None = None,
) -> bytes:
    request_headers = {"User-Agent": USER_AGENT, **dict(headers or {})}
    request = urllib.request.Request(url, headers=request_headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.read()
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        raise ToolError("HTTP request failed for {}: {}".format(url, error)) from error


def fetch_json(
    url: str,
    timeout: int = 20,
    headers: Mapping[str, str] | None = None,
) -> Dict[str, Any]:
    try:
        return json.loads(fetch_bytes(url, timeout, headers).decode("utf-8"))
    except json.JSONDecodeError as error:
        raise ToolError("Invalid JSON returned by {}".format(url)) from error

