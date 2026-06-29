"""Production reference sketch for a priority notification system."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class EventNormalizer(Protocol):
    def normalize(self, raw_event: dict) -> dict:
        """Return canonical event fields and source identifiers."""


class PreferenceService(Protocol):
    def get(self, user_id: str) -> dict:
        """Return channels, quiet hours, muted types, and priority rules."""


class PriorityModel(Protocol):
    def score(self, event: dict, user_context: dict) -> dict:
        """Return priority score and explanation reasons."""


class DeliveryRouter(Protocol):
    def route(self, event: dict, score: dict, preferences: dict) -> dict:
        """Choose delivery, digest, suppress, or escalation."""


class NotificationAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist event, score, route, delivery, and user-control evidence."""


# Production path:
# 1. Normalize incoming event.
# 2. Check idempotency and dedupe window.
# 3. Load user preferences and quiet-hour policy.
# 4. Score priority with explainable reasons.
# 5. Route to immediate delivery, digest, suppress, or escalation.
# 6. Emit metrics and audit evidence.
