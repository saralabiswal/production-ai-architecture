"""Audit sink for transcription events."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent


class AuditLog:
    """Collect stream admission, transcript, and rejection events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, stream_id: str, event_type: str, status: str, reason_codes: list[str]) -> AuditEvent:
        """Sequence 07: persist event evidence once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            stream_id=stream_id,
            event_type=event_type,
            status=status,
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
