"""Provider protocol for latency-quality routing.

Purpose: keep provider-specific SDK details outside the router service. The
service should call a stable adapter interface whether the backing model is
mocked, AWS Bedrock, OCI Generative AI, or another provider.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol

from ..schemas import LatencyQualityRequest, ModelRoute, ProviderResult, RetrievedContext


class ProviderError(Exception):
    """Base provider error.

    Purpose: give the service one error family to catch regardless of which
    concrete provider adapter raised it.
    """


class ProviderTimeout(ProviderError):
    """Provider timeout used to exercise fallback behavior."""


class ModelProvider(Protocol):
    """Stable provider boundary used by the router service.

    Purpose: the router owns identity, policy, profile, budget, cache, and
    validation. Providers only turn an approved request and selected route into
    normalized output or a normalized error.
    """

    call_count: int

    def generate(
        self,
        request: LatencyQualityRequest,
        route: ModelRoute,
        contexts: list[RetrievedContext],
    ) -> ProviderResult:
        """Sequence 19-20: return normalized provider output or raise an error.

        A real cloud adapter should translate from this lab contract into the
        provider API request, then translate the provider response back into
        `ProviderResult`.
        """

        ...
