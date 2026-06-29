"""Typed contracts for the AI capacity planning lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class WorkloadForecast:
    """Sequence 01: forecasted AI traffic for one model route."""

    route_id: str
    requests_per_minute: int
    average_input_tokens: int
    average_output_tokens: int
    peak_multiplier: float
    target_latency_ms: int


@dataclass(frozen=True)
class CapacityPool:
    """Current serving capacity and provider quota for a route."""

    route_id: str
    provider_tokens_per_minute: int
    gateway_replicas: int
    tokens_per_replica_per_minute: int
    max_concurrency_per_replica: int


@dataclass(frozen=True)
class CapacityRequest:
    """Capacity planning request with desired headroom."""

    request_id: str
    tenant_id: str
    forecast: WorkloadForecast
    headroom_percent: int
    idempotency_key: str


@dataclass(frozen=True)
class CapacityPlan:
    """Computed capacity plan."""

    required_tokens_per_minute: int
    required_concurrency: int
    required_replicas: int
    current_replicas: int
    provider_quota_ok: bool
    gateway_capacity_ok: bool
    recommended_action: str


@dataclass(frozen=True)
class CapacityResponse:
    """Stable response for ready, scale-required, quota-gap, and replayed plans."""

    request_id: str
    status: str
    plan: CapacityPlan | None
    reason_codes: list[str]
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Terminal evidence for capacity planning decisions."""

    event_id: str
    request_id: str
    status: str
    reason_codes: list[str]
