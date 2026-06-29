"""Human-review queue for resume screening."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ReviewPacket, ScreeningRequest, ScreeningScore


class ScreeningReviewQueue:
    """Create review packets for borderline candidates."""

    def __init__(self) -> None:
        self.packets: list[ReviewPacket] = []

    def enqueue(self, request: ScreeningRequest, score: ScreeningScore, reason_codes: list[str]) -> ReviewPacket:
        """Sequence 05: create one recruiter-review packet."""

        # The packet intentionally stores reason codes and score, not protected
        # attributes. Reviewers should see job-relevant evidence.
        packet = ReviewPacket(
            review_id=f"review_{len(self.packets) + 1}",
            candidate_id=request.resume.candidate_id,
            role_id=request.job.role_id,
            score=score.score,
            reason_codes=list(reason_codes),
        )
        self.packets.append(packet)
        return packet
