# lib-a

Retry a flaky call with exponential backoff.

```python
from lib_a import retry

@retry(attempts=5, on=(ConnectionError,))
def fetch(): ...
```

A sandbox library for the skills marketplace: publishing a GitHub release runs
`.github/workflows/release.yml`, which regenerates this library's Claude skill and
opens a PR on `skills-marketplace`.
