"""Audit sink for anomaly detection."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AnomalyRequest, AuditEvent


class AuditLog:
    """Collect terminal anomaly detection events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, request: AnomalyRequest, status: str, reason_codes: list[str]) -> AuditEvent:
        """Sequence 05: persist anomaly decision evidence once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            status=status,
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
