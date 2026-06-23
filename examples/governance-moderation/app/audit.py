"""Audit helpers for Governance Moderation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import hashlib
import json
from uuid import uuid4

from .schemas import AuditEvent, ModerationRequest, PolicyDecision


def hash_content(content: str) -> str:
    """Hash raw content so audit records avoid storing the content itself."""

    # Audit systems often need proof of what was moderated without retaining the
    # full user content in every log event. A hash gives a stable fingerprint.
    #
    # Example:
    #   the same content always produces the same SHA-256 hash
    #   but the audit event does not need to store the raw content body.
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


class AuditLog:
    """In-memory audit log that stores hashes instead of raw content."""

    def __init__(self) -> None:
        """Create the in-memory audit event store."""

        # Production would use an append-only store. A list keeps the same
        # append-only idea while staying easy to inspect in tests.
        self.events: list[AuditEvent] = []

    def write(self, request: ModerationRequest, decision: PolicyDecision, actor_id: str | None = None) -> AuditEvent:
        """Sequence 10-11 and 16-17: write a moderation or appeal audit event."""

        # Every allow, review, block, escalation, and appeal creates an audit
        # event. The audit record stores action and reason codes, not just a
        # final status string.
        #
        # Example:
        #   request.content_id = "post_123"
        #   decision.action = "block"
        #   decision.reason_codes = ["violence_blocked"]
        #   actor_id = request.user_id unless a reviewer/system actor is passed.
        event = AuditEvent(
            event_id=f"audit_{uuid4().hex[:12]}",
            content_id=request.content_id,
            action=decision.action,
            content_hash=hash_content(request.content),
            reason_codes=list(decision.reason_codes),
            actor_id=actor_id or request.user_id,
        )
        self.events.append(event)
        return event

    def snapshot(self) -> list[dict]:
        """Return audit events as plain dictionaries for display or tests."""

        # Dataclasses are convenient in Python code, but plain dictionaries are
        # easier for JSON APIs, web UIs, and assertions in tests.
        return [json.loads(json.dumps(event.__dict__)) for event in self.events]
