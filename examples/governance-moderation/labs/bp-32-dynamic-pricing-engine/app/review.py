"""Review queue for pricing changes."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import PricingRequest, ReviewPacket


class PricingReviewQueue:
    """Create review packets for sensitive pricing changes."""

    def __init__(self) -> None:
        self.packets: list[ReviewPacket] = []

    def enqueue(self, request: PricingRequest, reason_codes: list[str]) -> ReviewPacket:
        """Sequence 04: create a review packet for a pricing decision."""

        packet = ReviewPacket(f"review_{len(self.packets) + 1}", request.product_id, list(reason_codes))
        self.packets.append(packet)
        return packet
