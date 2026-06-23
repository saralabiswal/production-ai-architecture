"""Deterministic clinical signal extraction for the lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ClinicalSignal, MedicalIntakeRequest


class ClinicalSignalExtractor:
    """Extract non-diagnostic signals from symptoms and vitals."""

    def extract(self, request: MedicalIntakeRequest) -> list[ClinicalSignal]:
        """Sequence 04: return red-flag and category signals.

        Purpose: production systems may use models and medical ontologies here.
        The lab returns deterministic signals and never claims a diagnosis.
        """

        text = request.symptoms.lower()
        signals: list[ClinicalSignal] = []

        if "chest pain" in text or "shortness of breath" in text:
            signals.append(ClinicalSignal("cardiorespiratory_red_flag", "critical", ["emergency_symptom"]))
        if any(term in text for term in ["face drooping", "arm weakness", "slurred speech"]):
            signals.append(ClinicalSignal("neurologic_red_flag", "critical", ["stroke_like_symptom"]))
        if any(term in text for term in ["severe bleeding", "uncontrolled bleeding"]):
            signals.append(ClinicalSignal("bleeding_red_flag", "critical", ["emergency_symptom"]))

        fever = request.vitals.get("temperature_f")
        if fever and _safe_float(fever) >= 103.0:
            signals.append(ClinicalSignal("fever", "high", ["high_fever"]))

        if any(term in text for term in ["cough", "sore throat", "congestion", "fever"]):
            signals.append(ClinicalSignal("respiratory_or_infectious_symptoms", "medium", ["respiratory_terms"]))
        if any(term in text for term in ["rash", "itching", "skin"]):
            signals.append(ClinicalSignal("skin_symptoms", "medium", ["skin_terms"]))

        if not signals:
            signals.append(ClinicalSignal("general_symptoms", "low", ["general_terms"]))

        return signals


def _safe_float(value: str) -> float:
    try:
        return float(value)
    except ValueError:
        return 0.0
