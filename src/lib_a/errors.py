class RetryError(Exception):
    """Raised when every attempt failed. The last exception is chained as __cause__."""

    def __init__(self, attempts: int, last: BaseException) -> None:
        super().__init__(f"gave up after {attempts} attempts: {last!r}")
        self.attempts = attempts
        self.last = last
