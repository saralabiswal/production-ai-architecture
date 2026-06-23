"""Audit helpers for the Latency Quality Router example."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass
from typing import Any

from .schemas import LatencyBreakdown, LatencyQualityRequest, PolicyDecision, RouteDecision


def hash_text(text: str) -> str:
    """Hash prompt/output text so audit records avoid storing full payloads."""

    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class AuditEvent:
    """Audit record for one terminal routing decision."""

    request_id: str
    tenant_id: str
    action: str
    input_hash: str
    output_hash: str | None
    reason_codes: list[str]
    route_profile: str | None
    model_route: str | None
    latency_ms: int
    trace_id: str


class AuditLog:
    """In-memory append-only audit log."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(
        self,
        request: LatencyQualityRequest,
        action: str,
        decision: PolicyDecision,
        route_decision: RouteDecision | None,
        latency: LatencyBreakdown,
        trace_id: str,
        output: dict[str, Any] | None = None,
    ) -> AuditEvent:
        """Sequence 24 / Gate 7: record decision evidence for every terminal path."""

        output_text = str((output or {}).get("text", "")) if output else ""
        event = AuditEvent(
            request_id=request.request_id,
            tenant_id=request.tenant_id,
            action=action,
            input_hash=hash_text(request.task.content),
            output_hash=hash_text(output_text) if output_text else None,
            reason_codes=list(decision.reason_codes),
            route_profile=route_decision.profile_id if route_decision else None,
            model_route=route_decision.model_route if route_decision else None,
            latency_ms=latency.actual_ms,
            trace_id=trace_id,
        )
        self.events.append(event)
        return event

    def snapshot(self, limit: int = 50) -> list[dict[str, Any]]:
        """Return recent audit events as plain dictionaries."""

        return [asdict(event) for event in self.events[-limit:]]
