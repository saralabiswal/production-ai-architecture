"""Audit records for the AI Gateway learning example."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any


def hash_payload(payload: Any) -> str:
    """Hash a payload for traceability without storing raw content."""

    encoded = json.dumps(payload, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


@dataclass
class AuditEvent:
    """Single immutable-looking gateway decision record.

    Purpose: capture what happened, why it happened, which trace links to it,
    and hashes of the input/output involved in the decision.
    """

    request_id: str
    tenant_id: str
    action: str
    decision: dict[str, Any]
    trace_id: str
    input_hash: str | None = None
    output_hash: str | None = None
    latency_ms: int | None = None
    created_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat())


class AuditLog:
    """In-memory audit sink used by the local workbench."""

    def __init__(self) -> None:
        """Create the audit event list.

        Purpose: a production gateway would write to durable audit storage; this
        MVP keeps events in memory so the browser can display them immediately.
        """

        self.events: list[AuditEvent] = []

    def write(self, event: AuditEvent) -> None:
        """Sequence 10a/15c/24d: append one terminal decision event."""

        self.events.append(event)
