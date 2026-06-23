"""Audit sink for the Personalized Learning Assistant lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, LearningRequest


class AuditLog:
    """Collect terminal learning-assistant events for tests and learning."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, request: LearningRequest, status: str, reason_codes: list[str]) -> AuditEvent:
        """Sequence 13: persist terminal learning event evidence."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            learner_id=request.learner.learner_id,
            status=status,
            topic=request.topic,
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
