"""Deterministic model client for graceful degradation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import DegradationRequest, ModelResult


class ModelUnavailable(RuntimeError):
    """Raised when the model cannot serve the request."""


class DeterministicModelClient:
    """Local model stand-in with explicit availability controls."""

    def __init__(self) -> None:
        self.available = True
        self.fail_markers = {"model-down"}
        self.call_count = 0

    def generate(self, request: DegradationRequest) -> ModelResult:
        """Sequence 03: return model output or raise so fallbacks can run."""

        self.call_count += 1
        if not self.available or any(marker in request.content for marker in self.fail_markers):
            raise ModelUnavailable("model unavailable")
        return ModelResult(text=f"[model] {request.task.strip()} :: {request.content.strip()[:120]}", model="mock-large")
