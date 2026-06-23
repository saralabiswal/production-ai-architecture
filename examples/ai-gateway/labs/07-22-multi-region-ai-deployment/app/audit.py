"""Audit sink for multi-region routing."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, RegionRequest


class AuditLog:
    """Collect terminal region routing events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(
        self,
        request: RegionRequest,
        status: str,
        selected_region_id: str | None,
        reason_codes: list[str],
    ) -> AuditEvent:
        """Sequence 07: persist residency, failover, and region selection evidence."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            tenant_id=request.tenant_id,
            status=status,
            selected_region_id=selected_region_id,
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
