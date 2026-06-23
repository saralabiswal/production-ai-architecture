"""Review queue for multi-agent workflow conflicts."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ReviewPacket, WorkflowRequest


class WorkflowReviewQueue:
    """Create review packets for conflicting agent outputs."""

    def __init__(self) -> None:
        self.packets: list[ReviewPacket] = []

    def enqueue(self, request: WorkflowRequest, reason_codes: list[str]) -> ReviewPacket:
        """Sequence 08: create a human-review packet."""

        packet = ReviewPacket(
            review_id=f"review_{len(self.packets) + 1}",
            request_id=request.request_id,
            reason_codes=list(reason_codes),
        )
        self.packets.append(packet)
        return packet
