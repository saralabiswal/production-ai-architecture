"""Content hashing and audit logging for the AI Content Moderation lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from hashlib import sha256
from uuid import uuid4

from .schemas import AuditEvent, ContentModerationRequest, ModerationDecision


def hash_content(content: str) -> str:
    """Return a stable hash so audit can identify content without storing it."""

    return sha256(content.encode("utf-8")).hexdigest()


class AuditLog:
    """In-memory audit event collector."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, request: ContentModerationRequest, decision: ModerationDecision) -> AuditEvent:
        """Sequence 12: write a terminal moderation audit event."""

        event = AuditEvent(
            event_id=f"audit_{uuid4().hex[:12]}",
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            content_id=request.content_id,
            action=decision.action,
            reason_codes=list(decision.reason_codes),
            content_hash=hash_content(request.content),
        )
        self.events.append(event)
        return event
