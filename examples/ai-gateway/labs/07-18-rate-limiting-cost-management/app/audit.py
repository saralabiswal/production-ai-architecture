"""Audit sink for rate and cost decisions."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, UsageRequest


class AuditLog:
    """Collect terminal decision evidence."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(
        self,
        request: UsageRequest,
        status: str,
        decision: str,
        reason_codes: list[str],
        estimated_cents: int | None,
    ) -> AuditEvent:
        """Sequence 06: persist allow/deny/throttle evidence once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            tenant_id=request.tenant_id,
            status=status,
            decision=decision,
            reason_codes=list(reason_codes),
            estimated_cents=estimated_cents,
        )
        self.events.append(event)
        return event
