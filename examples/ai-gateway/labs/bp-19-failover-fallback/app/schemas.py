"""Typed contracts for the failover and fallback lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class FailoverRequest:
    """Sequence 01: one model request with degradation controls."""

    request_id: str
    tenant_id: str
    route_id: str
    prompt: str
    allow_degraded: bool
    idempotency_key: str


@dataclass(frozen=True)
class Route:
    """Provider route and its fallback relationship."""

    route_id: str
    provider_id: str
    model: str
    timeout_ms: int
    fallback_route_id: str | None = None


@dataclass(frozen=True)
class ProviderResult:
    """Provider output after a successful model call."""

    provider_id: str
    model: str
    text: str


@dataclass(frozen=True)
class ProviderAttempt:
    """One attempted provider route."""

    route_id: str
    provider_id: str
    status: str
    reason: str | None = None


@dataclass(frozen=True)
class FailoverResponse:
    """Stable response for success, degraded fallback, and failure."""

    request_id: str
    status: str
    text: str
    served_route_id: str | None
    attempts: list[ProviderAttempt]
    reason_codes: list[str]
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Terminal evidence for provider routing behavior."""

    event_id: str
    request_id: str
    status: str
    served_route_id: str | None
    reason_codes: list[str]
    attempts: list[ProviderAttempt] = field(default_factory=list)
