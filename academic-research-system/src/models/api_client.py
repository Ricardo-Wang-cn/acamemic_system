from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional

from src.utils.logger import get_logger


logger = get_logger(__name__)


class APIModelError(RuntimeError):
    """An OpenAI-compatible chat API call failed."""


class OpenAICompatibleClient:
    """Small dependency-free client for DeepSeek, Qwen, and compatible APIs."""

    def __init__(
        self,
        api_key: str,
        base_url: str,
        model: str,
        timeout_seconds: int = 90,
        max_retries: int = 5,
        retry_backoff_seconds: float = 1.0,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.max_retries = max(0, max_retries)
        self.retry_backoff_seconds = max(0.0, retry_backoff_seconds)

    @property
    def configured(self) -> bool:
        return bool(self.api_key and self.base_url and self.model)

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.2,
        max_tokens: int = 3000,
        json_output: bool = False,
    ) -> str:
        if not self.configured:
            raise APIModelError(
                "API model is not configured; set LLM_API_KEY, LLM_BASE_URL and LLM_MODEL"
            )
        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }
        if json_output:
            payload["response_format"] = {"type": "json_object"}
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        direct_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        use_direct_connection = False
        last_error: BaseException | None = None
        try:
            for attempt in range(self.max_retries + 1):
                request = urllib.request.Request(
                    self._endpoint(),
                    data=body,
                    headers={
                        "Authorization": "Bearer {}".format(self.api_key),
                        "Content-Type": "application/json",
                        "User-Agent": "AcademicResearchSystem/0.3",
                    },
                    method="POST",
                )
                try:
                    if use_direct_connection:
                        response_context = direct_opener.open(
                            request, timeout=self.timeout_seconds
                        )
                    else:
                        response_context = urllib.request.urlopen(
                            request, timeout=self.timeout_seconds
                        )
                    with response_context as response:
                        result = json.loads(response.read().decode("utf-8"))
                    break
                except urllib.error.HTTPError as error:
                    if error.code not in (408, 425, 429, 500, 502, 503, 504):
                        detail = error.read().decode("utf-8", errors="ignore")[:500]
                        raise APIModelError(
                            "API HTTP {}: {}".format(
                                error.code, detail or error.reason
                            )
                        ) from error
                    last_error = error
                except (urllib.error.URLError, TimeoutError, OSError) as error:
                    last_error = error

                logger.warning(
                    "API attempt %s/%s failed via %s: %s",
                    attempt + 1,
                    self.max_retries + 1,
                    "direct" if use_direct_connection else "system",
                    last_error,
                )

                if attempt >= self.max_retries:
                    assert last_error is not None
                    if isinstance(last_error, urllib.error.HTTPError):
                        detail = last_error.read().decode(
                            "utf-8", errors="ignore"
                        )[:500]
                        raise APIModelError(
                            "API HTTP {} after {} attempts: {}".format(
                                last_error.code,
                                attempt + 1,
                                detail or last_error.reason,
                            )
                        ) from last_error
                    raise APIModelError(
                        "API request failed after {} attempts: {}".format(
                            attempt + 1, last_error
                        )
                    ) from last_error
                # Tunnel errors require a no-proxy attempt, while SSL EOF and
                # other transient failures can affect either route. Alternating
                # keeps one broken route from consuming the full retry budget.
                use_direct_connection = not use_direct_connection
                time.sleep(self.retry_backoff_seconds * (2**attempt))
        except json.JSONDecodeError as error:
            raise APIModelError("API returned invalid JSON") from error
        try:
            content = result["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise APIModelError("API response does not contain assistant content") from error
        if not isinstance(content, str) or not content.strip():
            raise APIModelError("API returned empty assistant content")
        return content.strip()

    def _endpoint(self) -> str:
        if self.base_url.endswith("/chat/completions"):
            return self.base_url
        return self.base_url + "/chat/completions"
