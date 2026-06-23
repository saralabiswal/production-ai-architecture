"""Screening policy that turns scores into outcomes."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ScreeningScore

SHORTLIST_THRESHOLD = 80
REVIEW_THRESHOLD = 55


class ScreeningPolicy:
    """Apply deterministic hiring workflow thresholds."""

    def decide(self, score: ScreeningScore, redaction_reasons: list[str]) -> tuple[str, list[str]]:
        """Sequence 04: return final status and combined reason codes."""

        reasons = [*redaction_reasons, *score.reason_codes]

        # Missing required skills are a hard gate in this example. This keeps
        # rejection explainable and tied to role criteria rather than a vague
        # black-box rank.
        if score.missing_required:
            return "rejected", [*reasons, "missing_required_gate"]

        # Strong candidates can be shortlisted automatically because all hard
        # requirements passed and the score clears the approval threshold.
        if score.score >= SHORTLIST_THRESHOLD:
            return "shortlisted", [*reasons, "shortlist_threshold_met"]

        # Borderline candidates are not silently rejected. They enter review so
        # a recruiter can inspect evidence and avoid over-automating hiring.
        if score.score >= REVIEW_THRESHOLD:
            return "needs_review", [*reasons, "borderline_score_review"]

        return "rejected", [*reasons, "score_below_threshold"]
