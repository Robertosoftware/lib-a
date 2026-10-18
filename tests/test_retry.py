import random

import pytest

from lib_a import Backoff, RetryError, retry, retry_call


def flaky(failures: int, exc: type[Exception] = ConnectionError):
    calls = {"n": 0}

    def fn():
        calls["n"] += 1
        if calls["n"] <= failures:
            raise exc("boom")
        return "ok"

    return fn, calls


def test_succeeds_after_retries_and_sleeps_between():
    fn, calls = flaky(2)
    slept = []
    assert retry_call(fn, attempts=3, sleep=slept.append) == "ok"
    assert calls["n"] == 3
    assert slept == [0.1, 0.2]  # no sleep after the final attempt


def test_gives_up_with_retry_error_chaining_last():
    fn, _ = flaky(5)
    with pytest.raises(RetryError) as info:
        retry_call(fn, attempts=2, sleep=lambda _: None)
    assert info.value.attempts == 2
    assert isinstance(info.value.__cause__, ConnectionError)


def test_unlisted_exception_propagates_unwrapped():
    fn, calls = flaky(1, exc=KeyError)
    with pytest.raises(KeyError):
        retry_call(fn, on=(ConnectionError,), sleep=lambda _: None)
    assert calls["n"] == 1


def test_decorator_requires_call_and_keeps_metadata():
    @retry(attempts=2, sleep=lambda _: None)
    def hello(name: str) -> str:
        """Say hi."""
        return f"hi {name}"

    assert hello("rob") == "hi rob"
    assert hello.__doc__ == "Say hi."


def test_backoff_caps_and_jitter_bounds():
    delays = Backoff(base=1, factor=10, max_delay=50).delays()
    assert [next(delays) for _ in range(4)] == [1, 10, 50, 50]
    jittered = Backoff(base=1, factor=1, jitter=0.5).delays(random.Random(0))
    assert all(0.5 <= next(jittered) <= 1.5 for _ in range(100))


@pytest.mark.parametrize("kwargs", [{"factor": 0.5}, {"jitter": 2}, {"base": -1}])
def test_backoff_rejects_bad_config(kwargs):
    with pytest.raises(ValueError):
        Backoff(**kwargs)


def test_attempts_must_be_positive():
    with pytest.raises(ValueError):
        retry_call(lambda: None, attempts=0)
