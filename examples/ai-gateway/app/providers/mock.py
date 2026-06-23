"""Deterministic mock provider used by the AI Gateway workbench."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from ..budget import estimate_tokens
from ..schemas import GatewayRequest, ProviderResult, Route, Usage
from .base import ProviderError


class MockProvider:
    """Local provider adapter that behaves like a model without network calls."""

    def __init__(self, name: str, fail_on: tuple[str, ...] = ()) -> None:
        """Configure provider identity and optional failure markers.

        Purpose: `fail_on` lets the fallback scenario trigger a provider error
        using normal request content.
        """

        self.name = name
        self.fail_on = fail_on
        self.call_count = 0

    def generate(self, request: GatewayRequest, route: Route) -> ProviderResult:
        """Sequence 13d/17d/18d: return deterministic provider output.

        Purpose: simulate the provider adapter boundary while keeping the example
        fast, repeatable, offline-friendly, and easy to test.
        """

        # `call_count` helps tests prove that cache hits skip provider calls.
        self.call_count += 1
        prompt = request.input.task + "\n" + request.input.content

        # The fallback scenario includes `simulate-provider-failure` in content,
        # causing the primary provider to raise and the service to choose fallback.
        if any(marker in prompt for marker in self.fail_on):
            raise ProviderError(f"{self.name} simulated failure")

        # The response includes the selected model so readers can see which route
        # served the request in the UI and tests.
        text = f"[{route.model}] {request.input.task.strip()}"
        if request.input.content:
            text += f" :: {request.input.content.strip()[:120]}"

        # Usage is deterministic and tied to the same estimator used by budget
        # preflight checks.
        usage = Usage(
            input_tokens=estimate_tokens(prompt),
            output_tokens=min(request.options.max_output_tokens, estimate_tokens(text)),
        )
        return ProviderResult(
            text=text,
            usage=usage,
            raw={"provider": self.name, "model": route.model},
        )
