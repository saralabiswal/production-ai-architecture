"""Review queue and quarantine store for AI Content Moderation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from uuid import uuid4

from .schemas import EvidencePacket, ReviewItem


class ReviewQueue:
    """In-memory review queue."""

    def __init__(self) -> None:
        self.items: dict[str, ReviewItem] = {}

    def add(self, evidence: EvidencePacket, status: str) -> ReviewItem:
        """Sequence 09: add one item to review, escalation, or appeal queue."""

        item = ReviewItem(
            item_id=f"review_{uuid4().hex[:12]}",
            content_id=evidence.content_id,
            status=status,
            evidence=evidence,
        )
        self.items[item.item_id] = item
        return item

    def resolve(self, item_id: str, reviewer_id: str, outcome: str, notes: str = "") -> ReviewItem:
        """Resolve a review item with a human reviewer outcome."""

        item = self.items[item_id]
        item.status = "resolved"
        item.reviewer_id = reviewer_id
        item.outcome = outcome
        item.notes = notes
        return item


class QuarantineStore:
    """Stores blocked or escalated content IDs for operational follow-up."""

    def __init__(self) -> None:
        self.content_ids: list[str] = []

    def add(self, content_id: str) -> None:
        """Sequence 10: quarantine content that should not be visible."""

        self.content_ids.append(content_id)
