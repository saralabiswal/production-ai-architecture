"""Deterministic provider adapters for failover tests."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import FailoverRequest, ProviderResult, Route


class ProviderError(RuntimeError):
    """Raised when a provider fails or times out."""


class DeterministicProvider:
    """Provider adapter that can be configured to fail on prompt markers."""

    def __init__(self, provider_id: str, fail_markers: set[str] | None = None) -> None:
        self.provider_id = provider_id
        self.fail_markers = fail_markers or set()
        self.call_count = 0

    def generate(self, request: FailoverRequest, route: Route) -> ProviderResult:
        """Sequence 04: simulate provider success or failure."""

        self.call_count += 1
        if any(marker in request.prompt for marker in self.fail_markers):
            raise ProviderError(f"{self.provider_id} failed for marker")
        return ProviderResult(
            provider_id=self.provider_id,
            model=route.model,
            text=f"[{route.model}] {request.prompt.strip()[:120]}",
        )
