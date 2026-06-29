"""Typed contracts for the e-commerce AI search lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Product:
    """One searchable product record."""

    product_id: str
    title: str
    category: str
    description: str
    price_cents: int
    in_stock: bool
    tags: set[str] = field(default_factory=set)


@dataclass(frozen=True)
class SearchRequest:
    """Sequence 01: one user search request."""

    request_id: str
    tenant_id: str
    query: str
    user_preferences: set[str]
    category_filter: str | None
    idempotency_key: str


@dataclass(frozen=True)
class SearchHit:
    """One ranked product result with explanation evidence."""

    product: Product
    score: int
    reason_codes: list[str]


@dataclass(frozen=True)
class SearchResponse:
    """Stable response for completed, empty, denied, and replayed searches."""

    request_id: str
    status: str
    answer: str
    product_ids: list[str]
    reason_codes: list[str]
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Terminal evidence for the search decision."""

    event_id: str
    request_id: str
    tenant_id: str
    status: str
    product_ids: list[str]
    reason_codes: list[str]
