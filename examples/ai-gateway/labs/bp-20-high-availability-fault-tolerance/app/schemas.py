"""Typed contracts for the high availability and fault tolerance lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class AvailabilityRequest:
    """Sequence 01: one request entering a highly available AI control plane."""

    request_id: str
    tenant_id: str
    prompt: str
    idempotency_key: str


@dataclass(frozen=True)
class GatewayInstance:
    """One deployable gateway instance in a zone."""

    instance_id: str
    zone: str
    healthy: bool = True
    fail_markers: set[str] = field(default_factory=set)


@dataclass(frozen=True)
class DependencyStatus:
    """Health state for a dependency used by the gateway."""

    name: str
    critical: bool
    healthy: bool


@dataclass(frozen=True)
class InstanceAttempt:
    """One attempt to serve the request from an instance."""

    instance_id: str
    zone: str
    status: str
    reason: str | None = None


@dataclass(frozen=True)
class AvailabilityResponse:
    """Stable response for completed, degraded, unavailable, and replayed calls."""

    request_id: str
    status: str
    text: str
    served_instance_id: str | None
    served_zone: str | None
    attempts: list[InstanceAttempt]
    reason_codes: list[str]
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Terminal evidence for availability decisions."""

    event_id: str
    request_id: str
    status: str
    served_instance_id: str | None
    reason_codes: list[str]
    attempts: list[InstanceAttempt]
