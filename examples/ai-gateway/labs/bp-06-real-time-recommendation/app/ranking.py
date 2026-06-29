"""Deterministic ranker for the Real-time AI Recommendation lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import CandidateItem, RankedRecommendation, UserFeatures


class DeterministicRanker:
    """Rank candidates with explainable score components."""

    def rank(
        self,
        candidates: list[CandidateItem],
        features: UserFeatures,
        limit: int,
    ) -> list[RankedRecommendation]:
        """Sequence 07: score and sort eligible candidates."""

        ranked: list[RankedRecommendation] = []

        for item in candidates:
            overlap = features.interests & item.embedding_tags
            score = item.popularity * 0.45 + item.freshness * 0.25 + len(overlap) * 0.30
            reason_codes = ["popular", "fresh"]
            if overlap:
                reason_codes.append("interest_match")
            ranked.append(
                RankedRecommendation(
                    item_id=item.item_id,
                    title=item.title,
                    score=round(score, 4),
                    reason_codes=reason_codes,
                )
            )

        ranked.sort(key=lambda item: item.score, reverse=True)
        return ranked[:limit]
