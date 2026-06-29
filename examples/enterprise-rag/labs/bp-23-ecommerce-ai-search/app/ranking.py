"""Business and personalization ranking."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .schemas import SearchHit, SearchRequest


class ProductRanker:
    """Rank retrieved products after availability and preference boosts."""

    def rank(self, request: SearchRequest, hits: list[SearchHit]) -> list[SearchHit]:
        """Sequence 04: remove unavailable items and rank usable products."""

        ranked: list[SearchHit] = []
        for hit in hits:
            if not hit.product.in_stock:
                continue
            score = hit.score
            reasons = list(hit.reason_codes)
            preference_overlap = request.user_preferences & hit.product.tags
            if preference_overlap:
                score += 2 * len(preference_overlap)
                reasons.extend(f"preference:{pref}" for pref in sorted(preference_overlap))
            if hit.product.price_cents < 50000:
                score += 1
                reasons.append("value_boost")
            ranked.append(replace(hit, score=score, reason_codes=reasons))
        return sorted(ranked, key=lambda hit: (-hit.score, hit.product.price_cents, hit.product.product_id))
