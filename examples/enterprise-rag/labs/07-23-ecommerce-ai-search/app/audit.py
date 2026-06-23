"""Audit sink for e-commerce AI search."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, SearchRequest


class AuditLog:
    """Collect terminal search events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, request: SearchRequest, status: str, product_ids: list[str], reason_codes: list[str]) -> AuditEvent:
        """Sequence 06: persist search result evidence once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            tenant_id=request.tenant_id,
            status=status,
            product_ids=list(product_ids),
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
