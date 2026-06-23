"""Audit sink for capacity planning."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, CapacityRequest


class AuditLog:
    """Collect terminal capacity planning events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, request: CapacityRequest, status: str, reason_codes: list[str]) -> AuditEvent:
        """Sequence 06: persist planning outcome evidence once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            status=status,
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
