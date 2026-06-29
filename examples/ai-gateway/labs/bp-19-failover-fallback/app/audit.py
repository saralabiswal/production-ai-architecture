"""Audit sink for failover and fallback decisions."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, FailoverRequest, ProviderAttempt


class AuditLog:
    """Collect terminal routing events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(
        self,
        request: FailoverRequest,
        status: str,
        served_route_id: str | None,
        attempts: list[ProviderAttempt],
        reason_codes: list[str],
    ) -> AuditEvent:
        """Sequence 08: persist routing evidence once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            status=status,
            served_route_id=served_route_id,
            attempts=list(attempts),
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
