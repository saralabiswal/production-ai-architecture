"""Audit sink for notification decisions."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, NotificationEvent


class AuditLog:
    """Collect terminal notification events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, event: NotificationEvent, status: str, reason_codes: list[str]) -> AuditEvent:
        """Sequence 06: persist the decision evidence once."""

        audit = AuditEvent(
            audit_id=f"audit_{len(self.events) + 1}",
            event_id=event.event_id,
            user_id=event.user_id,
            status=status,
            reason_codes=list(reason_codes),
        )
        self.events.append(audit)
        return audit
