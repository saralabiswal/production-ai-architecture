"""Approved guidance retrieval for non-diagnostic medical triage."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ClinicalSignal, GuidanceSource


class ApprovedGuidanceStore:
    """Return preapproved guidance snippets for clinician-reviewed workflows."""

    def retrieve(self, signals: list[ClinicalSignal]) -> list[GuidanceSource]:
        """Sequence 05: retrieve guidance using signal categories."""

        categories = {signal.category for signal in signals}
        sources: list[GuidanceSource] = []

        if any("red_flag" in category for category in categories):
            sources.append(
                GuidanceSource(
                    "red_flag_guidance",
                    "Emergency Red Flag Guidance",
                    "Red flag symptoms require urgent escalation to emergency or clinician review.",
                )
            )
        if "fever" in categories or "respiratory_or_infectious_symptoms" in categories:
            sources.append(
                GuidanceSource(
                    "respiratory_triage",
                    "Respiratory Symptom Triage",
                    "Respiratory symptoms should be summarized for clinician review with duration and severity.",
                )
            )
        if "skin_symptoms" in categories:
            sources.append(
                GuidanceSource(
                    "skin_triage",
                    "Skin Symptom Triage",
                    "Skin symptoms should include duration, severity, spread, and associated symptoms.",
                )
            )
        if not sources:
            sources.append(
                GuidanceSource(
                    "general_triage",
                    "General Symptom Intake",
                    "Collect symptom duration, severity, context, and relevant history for clinician review.",
                )
            )

        return sources
