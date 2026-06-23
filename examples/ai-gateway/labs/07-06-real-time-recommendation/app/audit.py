"""Audit log for the Real-time AI Recommendation lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from uuid import uuid4

from .schemas import AuditEvent


class AuditLog:
    """In-memory serving audit trail."""

    def __init__(self) -> None:
        self.events: dict[str, AuditEvent] = {}

    def write(self, event: AuditEvent) -> str:
        """Sequence 11: write one terminal serving audit event."""

        event_id = f"audit_{uuid4().hex[:12]}"
        self.events[event_id] = event
        return event_id
