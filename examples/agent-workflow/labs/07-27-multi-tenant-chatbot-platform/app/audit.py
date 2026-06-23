"""Audit sink for multi-tenant chatbot decisions."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, ChatRequest


class AuditLog:
    """Collect terminal chatbot events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, request: ChatRequest, status: str, article_ids: list[str], reason_codes: list[str]) -> AuditEvent:
        """Sequence 07: persist tenant-scoped decision evidence once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            tenant_id=request.tenant_id,
            status=status,
            article_ids=list(article_ids),
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
