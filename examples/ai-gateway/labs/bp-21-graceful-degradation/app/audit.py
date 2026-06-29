"""Audit sink for graceful degradation decisions."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, DegradationRequest


class AuditLog:
    """Collect terminal degradation events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, request: DegradationRequest, status: str, source: str, reason_codes: list[str]) -> AuditEvent:
        """Sequence 07: persist the selected fallback path once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            status=status,
            source=source,
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
