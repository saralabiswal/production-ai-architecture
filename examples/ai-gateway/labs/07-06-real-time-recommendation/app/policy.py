"""Serving policy for real-time recommendations."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import CandidateItem, RecommendationRequest, UserFeatures


def evaluate_request(request: RecommendationRequest) -> list[str]:
    """Sequence 03: validate a recommendation request before retrieval."""

    reason_codes: list[str] = []
    if not request.user_id.strip():
        reason_codes.append("missing_user")
    if request.limit <= 0:
        reason_codes.append("invalid_limit")
    if request.latency_budget_ms <= 0:
        reason_codes.append("invalid_latency_budget")
    if request.surface not in {"home", "watch-next", "search"}:
        reason_codes.append("unsupported_surface")
    return reason_codes


def eligible_items(
    candidates: list[CandidateItem],
    features: UserFeatures,
) -> tuple[list[CandidateItem], list[str]]:
    """Sequence 06: apply item and user eligibility filters."""

    eligible: list[CandidateItem] = []
    reason_codes: list[str] = []

    for item in candidates:
        # Gate 2: blocked items are never recommended.
        if item.blocked:
            reason_codes.append(f"blocked_item:{item.item_id}")
            continue

        # Gate 3: do not recommend the same item the user recently saw.
        if item.item_id in features.recent_item_ids:
            reason_codes.append(f"recent_item:{item.item_id}")
            continue

        # Gate 4: age gates are deterministic policy, not ranker preference.
        if features.age < item.min_age:
            reason_codes.append(f"age_restricted:{item.item_id}")
            continue

        eligible.append(item)

    return eligible, reason_codes
