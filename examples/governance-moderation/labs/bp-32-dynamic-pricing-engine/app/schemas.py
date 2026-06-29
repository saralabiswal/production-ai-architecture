"""Typed contracts for the dynamic pricing engine lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PricingRequest:
    """Sequence 01: one product pricing decision."""

    request_id: str
    tenant_id: str
    product_id: str
    current_price_cents: int
    base_cost_cents: int
    demand_index: float
    inventory_units: int
    competitor_price_cents: int
    customer_segment: str
    idempotency_key: str


@dataclass(frozen=True)
class PriceRecommendation:
    """Raw price recommendation before governance checks."""

    recommended_price_cents: int
    reason_codes: list[str]


@dataclass(frozen=True)
class PricingDecision:
    """Stable pricing decision for approved, capped, review, denied, and replayed outcomes."""

    request_id: str
    status: str
    approved_price_cents: int | None
    review_id: str | None
    reason_codes: list[str]
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class ReviewPacket:
    """Human-review packet for high-impact price changes."""

    review_id: str
    product_id: str
    reason_codes: list[str]


@dataclass(frozen=True)
class AuditEvent:
    """Terminal evidence for pricing decisions."""

    event_id: str
    request_id: str
    product_id: str
    status: str
    reason_codes: list[str]
