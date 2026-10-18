from __future__ import annotations

import random
from collections.abc import Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class Backoff:
    """Delay schedule between attempts: base * factor**n, capped at max_delay.

    jitter is a fraction of each delay drawn uniformly in [-jitter, +jitter];
    0 (the default) gives a deterministic schedule.
    """

    base: float = 0.1
    factor: float = 2.0
    max_delay: float = 30.0
    jitter: float = 0.0

    def __post_init__(self) -> None:
        if self.base < 0 or self.max_delay < 0:
            raise ValueError("base and max_delay must be >= 0")
        if self.factor < 1:
            raise ValueError("factor must be >= 1")
        if not 0 <= self.jitter <= 1:
            raise ValueError("jitter must be in [0, 1]")

    def delays(self, rng: random.Random | None = None) -> Iterator[float]:
        """Yield delays forever; the caller decides how many to take."""
        rng = rng or random.Random()
        n = 0
        while True:
            delay = min(self.base * self.factor**n, self.max_delay)
            if self.jitter:
                delay *= 1 + rng.uniform(-self.jitter, self.jitter)
            yield max(delay, 0.0)
            n += 1
