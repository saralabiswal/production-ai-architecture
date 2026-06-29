"""Search policy and safety filters."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import SearchRequest

BLOCKED_TERMS = {"counterfeit", "stolen", "bypass warranty"}


def evaluate_request(request: SearchRequest) -> list[str]:
    """Sequence 02 / Gate 1: reject unsafe or unsupported search intent."""

    query = request.query.lower()
    if any(term in query for term in BLOCKED_TERMS):
        return ["blocked_search_intent"]
    if len(query.strip()) < 2:
        return ["empty_query"]
    return []
