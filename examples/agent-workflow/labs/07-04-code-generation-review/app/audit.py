"""In-memory audit trail for code generation review decisions."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent


class AuditLog:
    """Collect terminal audit events for tests and learning."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, event: AuditEvent) -> None:
        """Sequence 15: record one terminal generated-code decision."""

        self.events.append(event)
