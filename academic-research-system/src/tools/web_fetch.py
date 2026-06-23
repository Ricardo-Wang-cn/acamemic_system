from __future__ import annotations

import re
from html import unescape

from src.tools.http import fetch_bytes


def fetch_web_text(url: str, timeout: int = 20, max_chars: int = 20000) -> str:
    html = fetch_bytes(url, timeout).decode("utf-8", errors="ignore")
    html = re.sub(r"(?is)<(script|style).*?>.*?</\1>", " ", html)
    text = re.sub(r"(?s)<[^>]+>", " ", html)
    return " ".join(unescape(text).split())[:max_chars]

