"""Counsel review queue for legal document review."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ReviewPacket, RiskFinding


class CounselReviewQueue:
    """Store review packets for legal counsel."""

    def __init__(self) -> None:
        self.items: list[ReviewPacket] = []

    def add(self, doc_id: str, findings: list[RiskFinding], clause_types: list[str]) -> str:
        """Sequence 08: create counsel review packet."""

        packet = ReviewPacket(
            packet_id=f"review_{len(self.items) + 1}",
            doc_id=doc_id,
            findings=findings,
            clause_types=clause_types,
        )
        self.items.append(packet)
        return packet.packet_id
