"""Request policy for medical intake."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import MedicalIntakeRequest


def evaluate_intake(request: MedicalIntakeRequest) -> list[str]:
    """Sequence 03 / Gate 1: validate consent and request shape.

    Purpose: medical workflows should fail closed when consent, symptoms,
    severity, or duration are invalid. This runs before signal extraction or
    clinical guidance retrieval.
    """

    reason_codes: list[str] = []
    if "clinical_assist" not in request.patient.consent_flags:
        reason_codes.append("missing_clinical_assist_consent")
    if not request.symptoms.strip():
        reason_codes.append("missing_symptoms")
    if request.duration_days < 0:
        reason_codes.append("invalid_duration")
    if request.severity_0_to_10 < 0 or request.severity_0_to_10 > 10:
        reason_codes.append("invalid_severity")
    return reason_codes
