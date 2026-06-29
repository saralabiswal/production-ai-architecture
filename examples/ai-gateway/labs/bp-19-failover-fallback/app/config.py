"""Route table for the failover lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import Route


class RouteTable:
    """Resolve primary and fallback routes."""

    def __init__(self) -> None:
        self.routes = {
            "quality-primary": Route("quality-primary", "provider_a", "mock-large", 800, "quality-fallback"),
            "quality-fallback": Route("quality-fallback", "provider_b", "mock-small", 500, None),
            "no-fallback": Route("no-fallback", "provider_a", "mock-large", 800, None),
        }

    def get(self, route_id: str) -> Route | None:
        """Sequence 02: load the requested route."""

        return self.routes.get(route_id)

    def fallback_for(self, route: Route) -> Route | None:
        """Sequence 06: return fallback route when one is configured."""

        if not route.fallback_route_id:
            return None
        return self.routes.get(route.fallback_route_id)
