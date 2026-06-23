"""Triage policy for the Medical Diagnosis Assistant lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ClinicalSignal, MedicalIntakeRequest, TriageDecision


class TriagePolicy:
    """Convert signals into the next safe step."""

    def decide(self, request: MedicalIntakeRequest, signals: list[ClinicalSignal]) -> TriageDecision:
        """Sequence 06 / Gate 2: choose review or emergency routing.

        Purpose: this policy does not diagnose. It decides the safest next step:
        emergency escalation, urgent clinician review, normal clinician review,
        or insufficient-information handling.
        """

        if any(signal.severity == "critical" for signal in signals):
            return TriageDecision("emergency_referral", ["red_flag_emergency_referral"])
        if request.patient.age < 13:
            return TriageDecision("clinician_review", ["pediatric_clinician_review"])
        if request.severity_0_to_10 >= 8:
            return TriageDecision("urgent_clinician_review", ["high_severity_review"])
        if request.duration_days == 0 and request.severity_0_to_10 <= 2:
            return TriageDecision("clinician_review", ["early_low_severity_review"])
        return TriageDecision("clinician_review", ["diagnosis_requires_clinician"])
