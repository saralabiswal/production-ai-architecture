"""Audit sink for cache decisions."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, CacheRequest


class AuditLog:
    """Collect terminal cache events for the lab."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(
        self,
        request: CacheRequest,
        status: str,
        strategy: str,
        cache_key: str | None,
        reason_codes: list[str],
    ) -> AuditEvent:
        """Sequence 09: persist the cache decision evidence once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            tenant_id=request.tenant_id,
            status=status,
            strategy=strategy,
            cache_key=cache_key,
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
