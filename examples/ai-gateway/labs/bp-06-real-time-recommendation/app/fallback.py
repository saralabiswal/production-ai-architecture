"""Fallback recommendations for low-latency serving."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import CandidateItem, RankedRecommendation


def popular_fallback(items: list[CandidateItem], limit: int) -> list[RankedRecommendation]:
    """Sequence 09: return safe popular items when ranking cannot run."""

    safe_items = [item for item in items if not item.blocked and item.min_age == 0]
    safe_items.sort(key=lambda item: item.popularity, reverse=True)
    return [
        RankedRecommendation(
            item_id=item.item_id,
            title=item.title,
            score=round(item.popularity, 4),
            reason_codes=["popular_fallback"],
        )
        for item in safe_items[:limit]
    ]
