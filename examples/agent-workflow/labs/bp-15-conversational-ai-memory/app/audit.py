"""Audit sink for conversational memory."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, MemoryRequest


class AuditLog:
    """Collect terminal memory events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(
        self,
        request: MemoryRequest,
        status: str,
        recalled_memory_ids: list[str],
        stored_memory_id: str | None,
        reason_codes: list[str],
    ) -> AuditEvent:
        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            user_id=request.user_id,
            status=status,
            recalled_memory_ids=list(recalled_memory_ids),
            stored_memory_id=stored_memory_id,
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
