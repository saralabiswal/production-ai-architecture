"""Main orchestration for priority notifications."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .dedupe import DedupeStore
from .preferences import PreferenceRepository
from .router import NotificationRouter
from .schemas import NotificationDecision, NotificationEvent
from .scoring import PriorityScorer


class PriorityNotificationService:
    """Prioritize, dedupe, route, audit, and replay notification events."""

    def __init__(
        self,
        preferences: PreferenceRepository | None = None,
        dedupe: DedupeStore | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.preferences = preferences or PreferenceRepository()
        self.dedupe = dedupe or DedupeStore()
        self.scorer = PriorityScorer()
        self.router = NotificationRouter()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, NotificationDecision] = {}

    def handle(self, event: NotificationEvent) -> NotificationDecision:
        """Sequence 01-07: preference, dedupe, score, route, audit."""

        replayed = self._idempotency_results.get(event.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        preference = self.preferences.get(event.user_id)
        if event.event_type in preference.muted_event_types:
            return self._finish(event, "suppressed", None, 0, ["event_type_muted"])
        if self.dedupe.duplicate(event):
            return self._finish(event, "suppressed", None, 0, ["duplicate_source"])

        score, score_reasons = self.scorer.score(event, preference)
        status, channel, route_reasons = self.router.choose(score, preference)
        return self._finish(event, status, channel, score, [*score_reasons, *route_reasons])

    def _finish(
        self,
        event: NotificationEvent,
        status: str,
        channel: str | None,
        score: int,
        reason_codes: list[str],
    ) -> NotificationDecision:
        """Write audit and save idempotency result in one place."""

        audit = self.audit.write(event, status, reason_codes)
        decision = NotificationDecision(
            event_id=event.event_id,
            status=status,
            channel=channel,
            priority_score=score,
            reason_codes=list(reason_codes),
            audit_event_id=audit.audit_id,
        )
        self._idempotency_results[event.idempotency_key] = decision
        return decision
