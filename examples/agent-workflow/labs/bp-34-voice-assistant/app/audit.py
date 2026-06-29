"""Audit sink for voice turns."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, VoiceTurnRequest


class AuditLog:
    """Collect terminal events for assistant turns."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, request: VoiceTurnRequest, status: str, intent_name: str, reason_codes: list[str]) -> AuditEvent:
        """Sequence 08: persist the turn outcome once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            session_id=request.session_id,
            status=status,
            intent_name=intent_name,
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
