"""Human-review queue for financial documents."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import FinancialDocument, ReviewPacket


class ReviewQueue:
    """Create review packets for risky or invalid extraction."""

    def __init__(self) -> None:
        self.packets: list[ReviewPacket] = []

    def enqueue(self, document: FinancialDocument, reason_codes: list[str]) -> ReviewPacket:
        """Sequence 06: create a review packet."""

        packet = ReviewPacket(f"review_{len(self.packets) + 1}", document.document_id, list(reason_codes))
        self.packets.append(packet)
        return packet
