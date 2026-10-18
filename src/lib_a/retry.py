from __future__ import annotations

import functools
import time
from collections.abc import Callable
from typing import ParamSpec, TypeVar

from lib_a.backoff import Backoff
from lib_a.errors import RetryError

P = ParamSpec("P")
T = TypeVar("T")


def retry_call(
    fn: Callable[..., T],
    *args: object,
    attempts: int = 3,
    on: tuple[type[BaseException], ...] = (Exception,),
    backoff: Backoff | None = None,
    sleep: Callable[[float], None] = time.sleep,
    **kwargs: object,
) -> T:
    """Call fn until it returns, retrying exceptions listed in `on`.

    Exceptions not in `on` propagate immediately, unwrapped. After `attempts`
    failures, raises RetryError from the last exception. `sleep` is injectable
    so tests don't wait.
    """
    if attempts < 1:
        raise ValueError("attempts must be >= 1")
    delays = (backoff or Backoff()).delays()
    last: BaseException | None = None
    for attempt in range(1, attempts + 1):
        try:
            return fn(*args, **kwargs)
        except on as exc:
            last = exc
            if attempt < attempts:
                sleep(next(delays))
    assert last is not None
    raise RetryError(attempts, last) from last


def retry(
    *,
    attempts: int = 3,
    on: tuple[type[BaseException], ...] = (Exception,),
    backoff: Backoff | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    """Decorator form of retry_call. Must be called: @retry(), not @retry."""

    def decorate(fn: Callable[P, T]) -> Callable[P, T]:
        @functools.wraps(fn)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            return retry_call(fn, *args, attempts=attempts, on=on, backoff=backoff, sleep=sleep, **kwargs)

        return wrapper

    return decorate
