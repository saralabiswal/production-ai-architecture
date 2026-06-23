"""Production reference sketch for AI provider failover and fallback."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class RouteSelector(Protocol):
    def primary(self, request: dict) -> dict:
        """Return the primary provider/model route."""

    def fallback(self, route: dict, request: dict) -> dict | None:
        """Return an approved fallback route for the failed primary route."""


class ProviderHealthService(Protocol):
    def can_call(self, provider_id: str, region: str, model: str) -> bool:
        """Return False when health checks or circuit breakers block a provider."""

    def record_success(self, provider_id: str) -> None:
        """Record successful provider call."""

    def record_failure(self, provider_id: str, reason: str) -> None:
        """Record provider error, timeout, or rejected request."""


class ProviderClient(Protocol):
    def generate(self, route: dict, request: dict, timeout_ms: int) -> dict:
        """Call one provider route with a bounded timeout."""


class FallbackPolicy(Protocol):
    def degradation_allowed(self, request: dict, primary_route: dict) -> bool:
        """Return True when the route may produce degraded output."""


class FailoverAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist route attempts, health state, fallback, and terminal status."""


# Production path:
# 1. Resolve primary route and fallback policy.
# 2. Check provider health and circuit state.
# 3. Call primary route inside its timeout budget.
# 4. Record success or failure.
# 5. If allowed, select fallback route and repeat health/call checks.
# 6. Return completed, degraded, or provider_failed.
# 7. Emit metrics and audit evidence for every attempt.
