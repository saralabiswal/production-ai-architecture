"""Audit sink for the Automated Code Migration lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, MigrationChange, MigrationRequest


class AuditLog:
    """Collect terminal migration events for tests and learning."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, request: MigrationRequest, status: str, changes: list[MigrationChange], reason_codes: list[str]) -> AuditEvent:
        """Sequence 14: persist terminal migration evidence."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            status=status,
            changed_files=[change.path for change in changes],
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
