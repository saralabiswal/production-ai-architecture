"""Production reference sketch for graceful degradation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class DegradationPolicy(Protocol):
    def allowed_sources(self, request_context: dict) -> list[str]:
        """Return approved fallback sources in priority order."""


class ModelClient(Protocol):
    def generate(self, request: dict) -> dict:
        """Call the preferred model/provider."""


class LastKnownGoodCache(Protocol):
    def get(self, key: str, max_age_seconds: int) -> dict | None:
        """Return a fresh enough cached answer."""


class TemplateService(Protocol):
    def render(self, template_id: str, request: dict) -> dict:
        """Return a policy-approved bounded fallback response."""


class ReviewQueue(Protocol):
    def enqueue(self, request: dict, reason: str) -> str:
        """Create a human-review ticket."""


class DegradationAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist model failure, selected fallback, and user-visible status."""


# Production path:
# 1. Try the preferred model path.
# 2. On model unavailability, evaluate route-specific fallback policy.
# 3. Use smaller model, alternate provider, cache, template, or review queue only when allowed.
# 4. Return explicit source and degraded status to callers.
# 5. Emit metrics and audit evidence.
