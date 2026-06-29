"""Typed contracts for the Real-time AI Recommendation lab.

Learning comment format:
- Sequence XX: maps code to `docs/diagrams/real-time-recommendation/code-calling-sequence.md`.
- Purpose: explains why the object exists in the recommendation architecture.
- Gate N: marks an important low-latency serving decision.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal


@dataclass(frozen=True)
class RecommendationRequest:
    """Sequence 01: request for recommendations on a live product surface."""

    tenant_id: str
    user_id: str
    request_id: str
    surface: str
    event_type: str
    current_item_id: str | None = None
    latency_budget_ms: int = 80
    limit: int = 3
    idempotency_key: str = "default"

    # Metadata can carry locale, device type, experiment bucket, or page type.
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class CandidateItem:
    """Item that may be recommended."""

    item_id: str
    title: str
    category: str
    popularity: float
    freshness: float
    embedding_tags: set[str]
    blocked: bool = False
    min_age: int = 0


@dataclass(frozen=True)
class UserFeatures:
    """Low-latency user feature snapshot."""

    user_id: str
    interests: set[str]
    recent_item_ids: set[str] = field(default_factory=set)
    age: int = 18


@dataclass(frozen=True)
class RankedRecommendation:
    """One ranked recommendation with explainable score components."""

    item_id: str
    title: str
    score: float
    reason_codes: list[str]


@dataclass(frozen=True)
class AuditEvent:
    """Terminal serving audit event."""

    request_id: str
    user_id: str
    status: str
    recommended_item_ids: list[str]
    reason_codes: list[str]
    latency_budget_ms: int


@dataclass(frozen=True)
class RecommendationResponse:
    """Stable response for every recommendation path."""

    request_id: str
    status: Literal["served", "fallback", "policy_denied"]
    recommendations: list[RankedRecommendation]
    reason_codes: list[str]
    audit_event_id: str | None
    replayed: bool = False

    def to_dict(self) -> dict[str, Any]:
        """Convert nested dataclasses to plain dictionaries."""

        return asdict(self)
