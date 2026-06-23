"""Production reference sketch for AI high availability and fault tolerance."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class DependencyHealthService(Protocol):
    def critical_down(self) -> list[str]:
        """Return critical dependencies that require fail-closed behavior."""

    def noncritical_down(self) -> list[str]:
        """Return optional dependencies that cause degraded serving."""


class TrafficRouter(Protocol):
    def choose_instance(self, request: dict, excluded: set[str]) -> dict | None:
        """Return a healthy instance or region endpoint."""


class GatewayInstanceClient(Protocol):
    def handle(self, endpoint: dict, request: dict) -> dict:
        """Call one gateway instance with a bounded timeout."""


class IdempotencyStore(Protocol):
    def get(self, key: str) -> dict | None:
        """Return a stored result for a retry."""

    def put(self, key: str, result: dict) -> None:
        """Persist a terminal result in replicated storage."""


class AvailabilityAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist dependency health, routing attempts, and terminal status."""


# Production path:
# 1. Check idempotency in replicated storage.
# 2. Fail closed if identity or policy dependencies are down.
# 3. Mark degraded if noncritical dependencies are down.
# 4. Route to a healthy zone or region.
# 5. Retry another healthy instance within the request budget.
# 6. Return completed, degraded, or unavailable.
# 7. Emit metrics and audit evidence.
