"""Typed contracts for the priority notification lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class NotificationEvent:
    """Sequence 01: one incoming event that may notify a user."""

    event_id: str
    tenant_id: str
    user_id: str
    event_type: str
    title: str
    body: str
    severity: int
    source_id: str
    idempotency_key: str


@dataclass(frozen=True)
class UserPreference:
    """User-specific notification controls."""

    user_id: str
    channels: list[str]
    quiet_hours: bool
    muted_event_types: set[str] = field(default_factory=set)
    priority_keywords: set[str] = field(default_factory=set)


@dataclass(frozen=True)
class NotificationDecision:
    """Delivery, digest, suppress, or replay result."""

    event_id: str
    status: str
    channel: str | None
    priority_score: int
    reason_codes: list[str]
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Terminal evidence for notification decisions."""

    audit_id: str
    event_id: str
    user_id: str
    status: str
    reason_codes: list[str]
