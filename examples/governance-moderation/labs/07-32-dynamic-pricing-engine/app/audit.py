"""Audit sink for dynamic pricing."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, PricingRequest


class AuditLog:
    """Collect terminal pricing events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, request: PricingRequest, status: str, reason_codes: list[str]) -> AuditEvent:
        """Sequence 05: persist pricing decision evidence once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            product_id=request.product_id,
            status=status,
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
