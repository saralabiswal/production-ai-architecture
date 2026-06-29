"""Audit sink for live stream moderation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, StreamSegment


class AuditLog:
    """Collect terminal moderation actions."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, segment: StreamSegment, action: str, reason_codes: list[str]) -> AuditEvent:
        """Sequence 05: persist moderation evidence once."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            stream_id=segment.stream_id,
            segment_id=segment.segment_id,
            action=action,
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
