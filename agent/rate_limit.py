"""Per-key token bucket for managed client keys (feature-510, Q2: in-process, per container).

The bucket holds ``rate_per_min`` tokens and refills at ``rate_per_min / 60`` per second.
Counters reset on restart and are per process. The clock is injectable for tests.
"""
from __future__ import annotations

import time


class _Bucket:
    def __init__(self, rate_per_min: int, now: float) -> None:
        self.rate = rate_per_min
        self.tokens = float(rate_per_min)
        self.updated = now

    def take(self, now: float) -> tuple[bool, float]:
        self.tokens = min(float(self.rate), self.tokens + (now - self.updated) * self.rate / 60.0)
        self.updated = now
        if self.tokens >= 1.0:
            self.tokens -= 1.0
            return True, 0.0
        return False, (1.0 - self.tokens) * 60.0 / self.rate


class RateLimiter:
    def __init__(self) -> None:
        self._buckets: dict[str, _Bucket] = {}

    def check(self, key_id: str, rate_per_min: int, now: float | None = None) -> tuple[bool, float]:
        """Returns (allowed, retry_after_seconds). A changed rate starts a fresh bucket."""
        now = time.monotonic() if now is None else now
        bucket = self._buckets.get(key_id)
        if bucket is None or bucket.rate != rate_per_min:
            bucket = _Bucket(rate_per_min, now)
            self._buckets[key_id] = bucket
        return bucket.take(now)


RATE_LIMITER = RateLimiter()
