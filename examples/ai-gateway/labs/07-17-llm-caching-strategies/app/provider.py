"""Deterministic provider used to prove when the cache saves model calls."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .normalizer import canonical_prompt
from .schemas import CacheRequest, ProviderResult


class DeterministicLlmProvider:
    """Small local stand-in for a real Large Language Model provider."""

    def __init__(self) -> None:
        self.call_count = 0

    def generate(self, request: CacheRequest) -> ProviderResult:
        """Sequence 07: generate a deterministic response and count calls."""

        self.call_count += 1
        prompt = canonical_prompt(request.task, request.content)
        text = f"[{request.model}] {prompt[:120]}"
        return ProviderResult(
            text=text,
            input_tokens=max(1, len(prompt.split())),
            output_tokens=max(1, len(text.split())),
        )
