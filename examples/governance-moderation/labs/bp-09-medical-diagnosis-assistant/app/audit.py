"""Audit utilities for the Medical Diagnosis Assistant lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, GuidanceSource, MedicalIntakeRequest, TriageDecision


class AuditLog:
    """Collect terminal medical-assistant events for tests and learning."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(
        self,
        request: MedicalIntakeRequest,
        decision: TriageDecision,
        guidance: list[GuidanceSource],
    ) -> AuditEvent:
        """Sequence 12: persist terminal decision evidence."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            patient_id=request.patient.patient_id,
            status=decision.status,
            reason_codes=list(decision.reason_codes),
            guidance_source_ids=[source.source_id for source in guidance],
        )
        self.events.append(event)
        return event
