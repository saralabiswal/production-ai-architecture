"""Candidate retrieval for the Real-time AI Recommendation lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import CandidateItem, RecommendationRequest


class CandidateStore:
    """In-memory candidate source."""

    def __init__(self, items: list[CandidateItem] | None = None) -> None:
        self.items = list(items or default_items())

    def retrieve(self, request: RecommendationRequest) -> list[CandidateItem]:
        """Sequence 05: retrieve candidates for the current surface.

        Purpose: the lab uses category and popularity candidates instead of a
        vector index so the control path is visible. Production systems may use
        approximate-nearest-neighbor search, candidate generators, or retrieval
        services here.
        """

        if request.current_item_id:
            current = next((item for item in self.items if item.item_id == request.current_item_id), None)
            if current:
                return [item for item in self.items if item.category == current.category]
        return sorted(self.items, key=lambda item: item.popularity, reverse=True)


def default_items() -> list[CandidateItem]:
    """Return deterministic example catalog items."""

    return [
        CandidateItem("vid_ai_gateway", "AI Gateway Deep Dive", "architecture", 0.92, 0.80, {"ai", "platform"}),
        CandidateItem("vid_rag", "Enterprise RAG Patterns", "architecture", 0.88, 0.75, {"rag", "search"}),
        CandidateItem("vid_moderation", "Moderation Operations", "governance", 0.84, 0.90, {"safety", "policy"}),
        CandidateItem("vid_legacy", "Archived Platform Talk", "architecture", 0.40, 0.10, {"platform"}),
        CandidateItem("vid_blocked", "Blocked Internal Video", "architecture", 0.99, 0.99, {"ai"}, blocked=True),
        CandidateItem("vid_adult", "Advanced Security Incident Review", "security", 0.70, 0.80, {"security"}, min_age=21),
    ]
