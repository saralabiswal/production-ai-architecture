"""In-memory audit sink for the Email Assistant lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent


class AuditLog:
    """Collect terminal assistant run events for tests and learning."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, event: AuditEvent) -> None:
        """Sequence 15: persist one terminal run event."""

        self.events.append(event)
