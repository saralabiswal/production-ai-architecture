"""In-memory audit trail for the Enterprise Document Q&A lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent


class AuditLog:
    """Collect audit events in memory.

    Purpose: make audit behavior visible to tests. Production deployments would
    write immutable audit events to durable storage.
    """

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, event: AuditEvent) -> None:
        """Sequence 18: store one terminal decision event."""

        self.events.append(event)
