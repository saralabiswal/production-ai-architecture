"""Provider adapter contract for the AI Gateway example."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol

from ..schemas import GatewayRequest, ProviderResult, Route


class ProviderError(Exception):
    """Provider-side failure used to exercise fallback behavior."""

    pass


class ModelProvider(Protocol):
    """Interface every model provider adapter must implement.

    Purpose: `GatewayService` depends on this small contract, not on a specific
    SDK. Real gateways use this pattern to normalize many providers.
    """

    name: str

    def generate(self, request: GatewayRequest, route: Route) -> ProviderResult:
        """Sequence 13d/17d/18d: generate text for a selected route."""

        ...
