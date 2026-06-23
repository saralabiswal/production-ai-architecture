"""Review queue for live stream moderation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ReviewPacket, StreamSegment


class ReviewQueue:
    """Create review packets for live stream interventions."""

    def __init__(self) -> None:
        self.packets: list[ReviewPacket] = []

    def enqueue(self, segment: StreamSegment, reason_codes: list[str]) -> ReviewPacket:
        """Sequence 04: create one reviewer packet."""

        packet = ReviewPacket(
            review_id=f"review_{len(self.packets) + 1}",
            stream_id=segment.stream_id,
            segment_id=segment.segment_id,
            reason_codes=list(reason_codes),
        )
        self.packets.append(packet)
        return packet
