"""Audit sink for meeting summarization."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, SummarizeRequest


class AuditLog:
    """Collect terminal summarization events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, request: SummarizeRequest, status: str, reason_codes: list[str]) -> AuditEvent:
        """Sequence 07: persist summarization evidence once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            meeting_id=request.meeting.meeting_id,
            status=status,
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
