"""Audit sink for conflicting-source RAG."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, RagRequest


class AuditLog:
    """Collect terminal RAG events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, request: RagRequest, status: str, citations: list[str], reason_codes: list[str]) -> AuditEvent:
        """Sequence 06: persist answer/conflict/no-answer evidence once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            status=status,
            citations=list(citations),
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
