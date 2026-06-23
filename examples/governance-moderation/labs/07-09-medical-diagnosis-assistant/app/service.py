"""Main orchestration for the Medical Diagnosis Assistant lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .guidance import ApprovedGuidanceStore
from .intake_policy import evaluate_intake
from .review import ClinicianReviewQueue
from .schemas import (
    ClinicalSignal,
    GuidanceSource,
    MedicalAssistantResponse,
    MedicalIntakeRequest,
    ReviewPacket,
    TriageDecision,
)
from .signals import ClinicalSignalExtractor
from .triage_policy import TriagePolicy


class MedicalDiagnosisAssistantService:
    """Run non-diagnostic medical triage with clinician-review governance."""

    def __init__(
        self,
        extractor: ClinicalSignalExtractor | None = None,
        guidance: ApprovedGuidanceStore | None = None,
        triage_policy: TriagePolicy | None = None,
        review_queue: ClinicianReviewQueue | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.extractor = extractor or ClinicalSignalExtractor()
        self.guidance = guidance or ApprovedGuidanceStore()
        self.triage_policy = triage_policy or TriagePolicy()
        self.review_queue = review_queue or ClinicianReviewQueue()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, MedicalAssistantResponse] = {}

    def assess(self, request: MedicalIntakeRequest) -> MedicalAssistantResponse:
        """Sequence 02-13: assess one intake without autonomous diagnosis.

        Purpose: keep the safety path visible: idempotency, consent/request
        policy, clinical signal extraction, approved guidance retrieval, triage
        policy, clinician-review queue, audit, and stable response.
        """

        # Gate 0: retries return the original terminal result without duplicate
        # review packets or audit events.
        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        # Gate 1: consent and request shape are checked before signal extraction.
        request_errors = evaluate_intake(request)
        if request_errors:
            decision = TriageDecision("policy_denied", request_errors)
            return self._finish(request, decision, [], [], None)

        # Sequence 04-05: extract non-diagnostic signals and retrieve approved
        # guidance. Neither step creates a diagnosis.
        signals = self.extractor.extract(request)
        guidance = self.guidance.retrieve(signals)

        # Gate 2: triage policy chooses emergency or clinician-review routing.
        decision = self.triage_policy.decide(request, signals)

        review_packet_id = None
        if decision.status in {"emergency_referral", "urgent_clinician_review", "clinician_review"}:
            packet = self._review_packet(request, signals, decision, guidance)
            review_packet_id = self.review_queue.add(packet)

        return self._finish(request, decision, signals, guidance, review_packet_id)

    def _review_packet(
        self,
        request: MedicalIntakeRequest,
        signals: list[ClinicalSignal],
        decision: TriageDecision,
        guidance: list[GuidanceSource],
    ) -> ReviewPacket:
        """Sequence 08: build limited evidence for clinician review."""

        return ReviewPacket(
            packet_id=f"review_{len(self.review_queue.items) + 1}",
            request_id=request.request_id,
            patient_id=request.patient.patient_id,
            signals=signals,
            decision=decision,
            guidance_source_ids=[source.source_id for source in guidance],
        )

    def _finish(
        self,
        request: MedicalIntakeRequest,
        decision: TriageDecision,
        signals: list[ClinicalSignal],
        guidance: list[GuidanceSource],
        review_packet_id: str | None,
    ) -> MedicalAssistantResponse:
        """Sequence 12-13: audit, save idempotency result, and return response."""

        event = self.audit.write(request, decision, guidance)
        response = MedicalAssistantResponse(
            request_id=request.request_id,
            status=decision.status,
            patient_summary=self._summary(request),
            next_step=self._next_step(decision),
            signals=signals,
            citations=guidance,
            reason_codes=list(decision.reason_codes),
            review_packet_id=review_packet_id,
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        return response

    def _summary(self, request: MedicalIntakeRequest) -> str:
        """Create a non-diagnostic summary for review."""

        return (
            f"Patient reports symptoms for {request.duration_days} day(s) "
            f"with severity {request.severity_0_to_10}/10."
        )

    def _next_step(self, decision: TriageDecision) -> str:
        """Return the next step without diagnosis or treatment advice."""

        if decision.status == "emergency_referral":
            return "Route immediately to emergency guidance and clinician escalation."
        if decision.status == "urgent_clinician_review":
            return "Route to urgent clinician review."
        if decision.status == "clinician_review":
            return "Prepare intake summary for clinician review."
        return "Request cannot be processed until policy issues are resolved."
