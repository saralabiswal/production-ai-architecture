"""Audit sink for financial document processing."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, ProcessingRequest


class AuditLog:
    """Collect terminal processing events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, request: ProcessingRequest, status: str, reason_codes: list[str]) -> AuditEvent:
        """Sequence 07: persist processing evidence once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            document_id=request.document.document_id,
            status=status,
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
