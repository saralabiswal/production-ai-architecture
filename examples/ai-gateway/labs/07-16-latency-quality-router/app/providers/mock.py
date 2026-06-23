"""Deterministic mock provider for latency-quality routing tests.

Purpose: simulate the provider adapter boundary while keeping the lab fast,
repeatable, offline-friendly, and easy to test.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from ..budget import estimate_tokens
from ..schemas import LatencyQualityRequest, ModelRoute, ProviderResult, RetrievedContext
from .base import ProviderTimeout


class MockLatencyProvider:
    """Offline-friendly provider that simulates fast, standard, and quality models."""

    def __init__(self, name: str) -> None:
        """Store provider name and initialize the call counter.

        `call_count` helps tests prove that cache hits skip provider calls and
        fallback paths call the expected primary/fallback providers.
        """

        self.name = name
        self.call_count = 0

    def generate(
        self,
        request: LatencyQualityRequest,
        route: ModelRoute,
        contexts: list[RetrievedContext],
    ) -> ProviderResult:
        """Sequence 19-20: return deterministic output for the selected route.

        The mock keeps tests repeatable while still making route, latency, and
        validation behavior visible.
        """

        # Count every provider call so tests can prove whether cache, policy,
        # review, or fallback logic skipped or reached this boundary.
        self.call_count += 1
        prompt = f"{request.task.type}\n{request.task.content}"

        # The fallback scenario includes `simulate-provider-timeout` in the
        # prompt. Only the quality provider times out, so the router can degrade
        # to the configured fallback route.
        if self.name == "mock-quality" and "simulate-provider-timeout" in prompt:
            raise ProviderTimeout("simulated provider timeout")

        # Grounded-answer validation requires citations. The unsupported-claim
        # scenario intentionally omits citations so the validation gate fails.
        citations = [contexts[0].chunk_id] if contexts and "unsupported-claim" not in prompt else []

        # The text includes the selected model so readers can see which route
        # served the request in tests and the browser workbench.
        if request.task.type == "classification":
            text = f"[{route.model}] class=support priority=normal"
        elif contexts:
            text = f"[{route.model}] {contexts[0].text}"
        else:
            text = f"[{route.model}] {request.task.content.strip()[:160]}"

        # Usage and latency are deterministic so budget, quality, and audit
        # behavior stay predictable across test runs.
        return ProviderResult(
            text=text,
            citations=citations,
            confidence=route.quality_score,
            latency_ms=max(20, int(route.timeout_ms * 0.55)),
            input_tokens=estimate_tokens(prompt),
            output_tokens=estimate_tokens(text),
        )
