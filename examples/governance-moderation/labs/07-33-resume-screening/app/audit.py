"""Audit sink for screening decisions."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, ScreeningRequest


class AuditLog:
    """Collect terminal screening events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, request: ScreeningRequest, status: str, score: int, reason_codes: list[str]) -> AuditEvent:
        """Sequence 06: persist screening evidence once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            candidate_id=request.resume.candidate_id,
            status=status,
            score=score,
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
