"""Typed contracts for the multi-region AI deployment lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RegionRequest:
    """Sequence 01: one AI request with residency and failover requirements."""

    request_id: str
    tenant_id: str
    user_region: str
    data_classification: str
    prompt: str
    allow_cross_region_failover: bool
    idempotency_key: str


@dataclass(frozen=True)
class Region:
    """One deployable AI serving region."""

    region_id: str
    residency_group: str
    healthy: bool
    latency_ms: int
    replication_lag_seconds: int


@dataclass(frozen=True)
class RegionDecision:
    """Routing decision before the provider call."""

    status: str
    selected_region_id: str | None
    candidate_region_ids: list[str]
    reason_codes: list[str]


@dataclass(frozen=True)
class RegionResponse:
    """Stable response for completed, failed-over, denied, and replayed calls."""

    request_id: str
    status: str
    selected_region_id: str | None
    text: str
    reason_codes: list[str]
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Terminal evidence for multi-region routing."""

    event_id: str
    request_id: str
    tenant_id: str
    status: str
    selected_region_id: str | None
    reason_codes: list[str]
