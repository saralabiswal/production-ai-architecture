"""Typed contracts for the rate limiting and cost management lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class UsageRequest:
    """Sequence 01: one AI API request that must be limited and costed."""

    request_id: str
    tenant_id: str
    app_id: str
    user_id: str
    model: str
    prompt: str
    max_output_tokens: int
    priority: str
    idempotency_key: str


@dataclass(frozen=True)
class TenantPlan:
    """Tenant limits used by the gateway before provider access."""

    tenant_id: str
    requests_per_minute: int
    daily_budget_cents: int
    model_price_per_1k_tokens_cents: dict[str, int]
    priority_multipliers: dict[str, float] = field(default_factory=lambda: {"normal": 1.0, "high": 1.5})


@dataclass(frozen=True)
class CostEstimate:
    """Estimated usage and cost for one request."""

    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cents: int


@dataclass(frozen=True)
class UsageReceipt:
    """Reservation recorded when a request is allowed."""

    receipt_id: str
    request_id: str
    tenant_id: str
    estimated_cents: int
    remaining_budget_cents: int


@dataclass(frozen=True)
class GatewayUsageResponse:
    """Stable response for allowed, denied, throttled, and replayed requests."""

    request_id: str
    status: str
    decision: str
    estimate: CostEstimate | None
    receipt_id: str | None
    reason_codes: list[str]
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Terminal evidence for limit and cost decisions."""

    event_id: str
    request_id: str
    tenant_id: str
    status: str
    decision: str
    reason_codes: list[str]
    estimated_cents: int | None
