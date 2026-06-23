from __future__ import annotations

import time
from functools import wraps
from typing import Any, Callable, Tuple, Type


class ToolError(RuntimeError):
    """A recoverable external-tool failure."""


class ModelUnavailableError(RuntimeError):
    """The local analysis model cannot be loaded or invoked."""


def retry(
    attempts: int = 2,
    delay_seconds: float = 1.0,
    exceptions: Tuple[Type[BaseException], ...] = (Exception,),
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        def wrapped(*args: Any, **kwargs: Any) -> Any:
            last_error: BaseException | None = None
            for index in range(max(1, attempts)):
                try:
                    return func(*args, **kwargs)
                except exceptions as error:
                    last_error = error
                    if index + 1 < attempts:
                        time.sleep(delay_seconds * (index + 1))
            assert last_error is not None
            raise last_error

        return wrapped

    return decorator

