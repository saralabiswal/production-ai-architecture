"""In-memory review queue for Governance Moderation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from uuid import uuid4

from .schemas import EvidencePacket, ReviewItem


class ReviewQueue:
    """In-memory reviewer queue for review, escalation, and appeals."""

    def __init__(self) -> None:
        """Create the queue store."""

        # Keyed by generated review item ID so tests and the UI can retrieve a
        # specific queued item.
        #
        # Example:
        #   self.items["review_ab12cd34ef56"] -> ReviewItem(...)
        self.items: dict[str, ReviewItem] = {}

    def add(self, evidence: EvidencePacket, status: str = "pending") -> ReviewItem:
        """Sequence 08b-09b and 14-15: add evidence to the review queue."""

        # The queue item points back to the content and carries the evidence
        # packet that explains why a human needs to look at it.
        #
        # Example:
        #   status="pending" for normal review
        #   status="escalated" for critical content
        #   status="appeal_pending" for appeals
        item = ReviewItem(
            item_id=f"review_{uuid4().hex[:12]}",
            content_id=evidence.content_id,
            status=status,
            evidence=evidence,
        )
        # Store the item so a later resolve call can mutate reviewer metadata.
        self.items[item.item_id] = item
        return item

    def resolve(self, item_id: str, reviewer_id: str, outcome: str, notes: str = "") -> ReviewItem:
        """Resolve a queued item with reviewer metadata."""

        # In this learning example, resolving is a direct dictionary lookup.
        #
        # Example:
        #   resolve("review_123", "reviewer_7", "approved", "Allowed with note")
        #   sets status="resolved", reviewer_id="reviewer_7", outcome="approved".
        item = self.items[item_id]
        item.status = "resolved"
        item.reviewer_id = reviewer_id
        item.outcome = outcome
        item.notes = notes
        return item
