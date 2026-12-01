"""Token buckets per (endpoint, credential) from rate_limit_rpm / rate_limit_tpm (S₁.1 v1.1 08.7, R4).
Process memory only; the truth about calls stays in the call protocol (04.4)."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable


class _Bucket:
    def __init__(self, per_minute: int, now: float) -> None:
        self.capacity = float(per_minute)
        self.rate = per_minute / 60.0
        self.level = float(per_minute)
        self.at = now

    def refill(self, now: float) -> None:
        self.level = min(self.capacity, self.level + (now - self.at) * self.rate)
        self.at = now

    def wait_for(self, amount: float) -> float:
        if amount > self.capacity:
            return float("inf")
        return 0.0 if self.level >= amount else (amount - self.level) / self.rate


class RateLimiter:
    def __init__(self, clock: Callable[[], float] = time.monotonic,
                 sleep: Callable[[float], None] = time.sleep) -> None:
        self.clock = clock
        self.sleep = sleep
        self._lock = threading.Lock()
        self._buckets: dict[tuple[str, str, str], _Bucket] = {}

    def acquire(self, key: tuple[str, str], rpm: int | None, tpm: int | None, tokens: int, max_wait_s: float) -> bool:
        """Take one request and `tokens` tokens; wait up to `max_wait_s`. False ⇒ not within the wait bound."""
        if rpm is None and tpm is None:
            return True
        waited = 0.0
        while True:
            with self._lock:
                now = self.clock()
                need: list[tuple[_Bucket, float]] = []
                for kind, limit, amount in (("rpm", rpm, 1.0), ("tpm", tpm, float(tokens))):
                    if limit is None:
                        continue
                    b = self._buckets.setdefault((key[0], key[1], kind), _Bucket(limit, now))
                    b.refill(now)
                    need.append((b, amount))
                wait = max((b.wait_for(a) for b, a in need), default=0.0)
                if wait == 0.0:
                    for b, a in need:
                        b.level -= a
                    return True
            if wait == float("inf") or waited + wait > max_wait_s:
                return False
            self.sleep(wait)
            waited += wait
