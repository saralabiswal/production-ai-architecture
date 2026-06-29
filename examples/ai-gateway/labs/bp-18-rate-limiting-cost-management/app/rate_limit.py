"""Fixed-window rate limiter."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations


class ManualClock:
    """Controllable clock used to test minute windows without sleeping."""

    def __init__(self, start_seconds: int = 1_700_000_000) -> None:
        self._now = start_seconds

    def now(self) -> int:
        return self._now

    def advance(self, seconds: int) -> None:
        self._now += seconds


class FixedWindowRateLimiter:
    """Track how many requests a tenant has made in the current minute."""

    def __init__(self, clock: ManualClock | None = None) -> None:
        self.clock = clock or ManualClock()
        self._counts: dict[tuple[str, int], int] = {}

    def allow(self, tenant_id: str, limit: int) -> bool:
        """Sequence 03: reserve one request if the tenant is under its limit."""

        window = self.clock.now() // 60
        key = (tenant_id, window)
        used = self._counts.get(key, 0)
        if used >= limit:
            return False
        self._counts[key] = used + 1
        return True

    def usage(self, tenant_id: str) -> int:
        """Return current-window usage for tests and readers."""

        return self._counts.get((tenant_id, self.clock.now() // 60), 0)
