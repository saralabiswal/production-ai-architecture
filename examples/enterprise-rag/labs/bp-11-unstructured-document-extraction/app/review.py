"""Human review queue for extraction exceptions."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ExtractedField, ReviewPacket


class ExtractionReviewQueue:
    """Store review packets for low-confidence or incomplete extractions."""

    def __init__(self) -> None:
        self.items: list[ReviewPacket] = []

    def add(
        self,
        doc_id: str,
        target_schema: str,
        fields: list[ExtractedField],
        reason_codes: list[str],
    ) -> str:
        """Sequence 09: create a compact review packet."""

        packet = ReviewPacket(
            packet_id=f"review_{len(self.items) + 1}",
            doc_id=doc_id,
            target_schema=target_schema,
            extracted_fields=fields,
            reason_codes=list(reason_codes),
        )
        self.items.append(packet)
        return packet.packet_id
