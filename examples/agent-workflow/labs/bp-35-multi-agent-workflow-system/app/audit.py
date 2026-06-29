"""Audit sink for multi-agent workflows."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, AgentResult, WorkflowRequest


class AuditLog:
    """Collect terminal workflow events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, request: WorkflowRequest, status: str, results: list[AgentResult], reason_codes: list[str]) -> AuditEvent:
        """Sequence 09: persist workflow evidence once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            status=status,
            task_count=len(results),
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
