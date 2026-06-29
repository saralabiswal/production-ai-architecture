"""Human-review queue for requests that should not use weak fallbacks."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import DegradationRequest, ReviewTicket


HIGH_RISK_TERMS = {"medical", "legal", "financial advice", "safety incident"}


class ReviewQueue:
    """Collect review tickets for high-risk or no-fallback requests."""

    def __init__(self) -> None:
        self.tickets: list[ReviewTicket] = []

    def high_risk(self, request: DegradationRequest) -> bool:
        """Return True when template/cached fallback should not be final."""

        text = f"{request.task} {request.content}".lower()
        return any(term in text for term in HIGH_RISK_TERMS)

    def enqueue(self, request: DegradationRequest, reason: str) -> ReviewTicket:
        """Sequence 06: create a human-review fallback ticket."""

        ticket = ReviewTicket(ticket_id=f"review_{len(self.tickets) + 1}", request_id=request.request_id, reason=reason)
        self.tickets.append(ticket)
        return ticket
