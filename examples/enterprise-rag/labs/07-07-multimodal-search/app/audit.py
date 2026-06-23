"""In-memory audit sink for the Multi-modal Search lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent


class AuditLog:
    """Collect terminal search events for tests and learning.

    Purpose: production search systems need evidence for why a result was shown,
    hidden, denied, or returned empty. The lab stores events in memory so tests
    can prove duplicate idempotency keys do not create duplicate audit entries.
    """

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, event: AuditEvent) -> None:
        """Sequence 11: persist one terminal audit event."""

        self.events.append(event)
