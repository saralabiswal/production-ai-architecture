"""Route selection and fallback lookup for latency-quality profiles."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .config import RouterConfig
from .schemas import ModelRoute, RouteProfile


class RoutingError(Exception):
    """Route selection failure with a stable reason code."""

    def __init__(self, reason_code: str) -> None:
        super().__init__(reason_code)
        self.reason_code = reason_code


class RoutePlanner:
    """Selects provider/model route after profile and budget decisions."""

    def __init__(self, config: RouterConfig) -> None:
        self.config = config

    def select_route(self, profile: RouteProfile, override_route_id: str | None = None) -> ModelRoute:
        """Sequence 13-14 / Gate 4: choose an enabled and healthy model route."""

        route_id = override_route_id or profile.model_route_id
        route = self.config.routes.get(route_id)
        if route is None:
            raise RoutingError("route_not_found")
        if not route.enabled:
            raise RoutingError("route_disabled")
        if route.health_score < 0.5:
            fallback = self.fallback_route(route)
            if fallback is None:
                raise RoutingError("route_unhealthy")
            return fallback
        return route

    def fallback_route(self, route: ModelRoute) -> ModelRoute | None:
        """Return the route-approved fallback, if one exists."""

        if not route.fallback_route_id:
            return None
        fallback = self.config.routes.get(route.fallback_route_id)
        if fallback is None or not fallback.enabled or fallback.health_score < 0.5:
            return None
        return fallback
