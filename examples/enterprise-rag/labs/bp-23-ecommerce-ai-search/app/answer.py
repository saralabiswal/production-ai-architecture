"""Grounded answer composer for product search."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import SearchHit, SearchRequest


class SearchAnswerComposer:
    """Compose the response only from selected product evidence."""

    def compose(self, request: SearchRequest, hits: list[SearchHit]) -> str:
        """Sequence 05: produce a concise grounded shopping answer."""

        if not hits:
            return f"No in-stock products matched '{request.query}'. Try a broader query or remove filters."
        parts = []
        for hit in hits[:3]:
            price = f"${hit.product.price_cents / 100:.2f}"
            parts.append(f"{hit.product.title} ({price})")
        return "Recommended: " + "; ".join(parts)
