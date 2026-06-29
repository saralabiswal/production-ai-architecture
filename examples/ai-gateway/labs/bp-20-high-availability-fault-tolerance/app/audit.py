"""Audit sink for availability decisions."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, AvailabilityRequest, InstanceAttempt


class AuditLog:
    """Collect terminal availability events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(
        self,
        request: AvailabilityRequest,
        status: str,
        served_instance_id: str | None,
        attempts: list[InstanceAttempt],
        reason_codes: list[str],
    ) -> AuditEvent:
        """Sequence 07: persist availability evidence once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            status=status,
            served_instance_id=served_instance_id,
            attempts=list(attempts),
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
