"""Typed contracts for the graceful degradation lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DegradationRequest:
    """Sequence 01: one request with explicit fallback permissions."""

    request_id: str
    tenant_id: str
    task: str
    content: str
    allow_cached: bool
    allow_template: bool
    require_fresh: bool
    idempotency_key: str


@dataclass(frozen=True)
class ModelResult:
    """Successful model output."""

    text: str
    model: str


@dataclass(frozen=True)
class ReviewTicket:
    """Human-review fallback ticket."""

    ticket_id: str
    request_id: str
    reason: str


@dataclass(frozen=True)
class DegradationResponse:
    """Stable response for completed, degraded, queued, unavailable, and replayed calls."""

    request_id: str
    status: str
    source: str
    text: str
    reason_codes: list[str]
    review_ticket_id: str | None = None
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Terminal evidence for graceful degradation decisions."""

    event_id: str
    request_id: str
    status: str
    source: str
    reason_codes: list[str]
