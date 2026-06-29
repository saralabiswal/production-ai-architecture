"""Provider health and circuit-breaker state."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations


class ProviderHealth:
    """Track provider health and open circuits."""

    def __init__(self) -> None:
        self._healthy: dict[str, bool] = {"provider_a": True, "provider_b": True}
        self._failures: dict[str, int] = {}
        self.open_after_failures = 2

    def set_health(self, provider_id: str, healthy: bool) -> None:
        """Set provider health directly for deterministic tests."""

        self._healthy[provider_id] = healthy

    def can_call(self, provider_id: str) -> bool:
        """Sequence 03: skip providers that are unhealthy or circuit-open."""

        if not self._healthy.get(provider_id, False):
            return False
        return self._failures.get(provider_id, 0) < self.open_after_failures

    def record_success(self, provider_id: str) -> None:
        """Reset failure count after a successful provider call."""

        self._failures[provider_id] = 0

    def record_failure(self, provider_id: str) -> None:
        """Increment failure count so repeated failures open the circuit."""

        self._failures[provider_id] = self._failures.get(provider_id, 0) + 1

    def failure_count(self, provider_id: str) -> int:
        """Return failure count for tests and readers."""

        return self._failures.get(provider_id, 0)
