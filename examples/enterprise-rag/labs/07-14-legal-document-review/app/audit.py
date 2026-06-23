"""Audit sink for legal document review."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, LegalReviewRequest, RiskFinding


class AuditLog:
    """Collect terminal legal review events."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(self, request: LegalReviewRequest, status: str, findings: list[RiskFinding], reason_codes: list[str]) -> AuditEvent:
        """Sequence 12: persist terminal legal review evidence."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            doc_id=request.document.doc_id,
            status=status,
            finding_codes=[finding.code for finding in findings],
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
