"""Route selection for the AI Gateway example."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .config import GatewayConfig
from .schemas import GatewayRequest, Route


class RoutingError(Exception):
    """Typed routing failure that can be surfaced as a policy denial."""

    def __init__(self, reason_code: str):
        """Store the machine-readable routing failure reason."""

        super().__init__(reason_code)
        self.reason_code = reason_code


class RoutePlanner:
    """Chooses primary and fallback model routes from gateway config."""

    def __init__(self, config: GatewayConfig):
        """Store immutable route configuration for later lookups."""

        self.config = config

    def select_route(self, request: GatewayRequest) -> Route:
        """Sequence 09b-10b: choose the route for an allowed request.

        Purpose: honor an explicit model request when present; otherwise use
        the caller's quality tier to pick the configured route.
        """

        # Direct model selection is optional but still goes through the gateway
        # route table so provider, timeout, fallback, and pricing remain known.
        #
        # Example:
        #   requested_model = "mock-large"
        #   route table has premium -> model "mock-large"
        #   result -> premium route
        if request.options.requested_model:
            return self._route_for_model(request.options.requested_model)

        # No explicit model was requested, so route by quality tier.
        #
        # Example:
        #   quality_tier = "standard"
        #   config.routes["standard"] -> mock-small route
        route = self.config.routes.get(request.options.quality_tier)
        if route is None:
            raise RoutingError("route_not_found")
        return route

    def fallback_route(self, route: Route) -> Route | None:
        """Sequence 15d-16d: return the configured degraded route, if any."""

        # Not every route needs a fallback. Returning None lets the service fail
        # closed when degraded execution is not available.
        #
        # Example:
        #   primary route fallback_route_id = "fallback"
        #   config.routes["fallback"] -> fallback route
        if not route.fallback_route_id:
            return None
        return self.config.routes.get(route.fallback_route_id)

    def _route_for_model(self, model: str) -> Route:
        """Find the gateway route that owns a requested model name."""

        # The route table is still the source of truth. We search routes by
        # model name instead of letting the HTTP caller choose a provider
        # directly.
        for route in self.config.routes.values():
            if route.model == model:
                return route
        raise RoutingError("requested_model_has_no_route")
