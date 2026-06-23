"""Policy checks for the Personalized Learning Assistant lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import LearningRequest

SUPPORTED_MODES = {"practice", "explain", "quiz"}
BLOCKED_TERMS = {"exam answers", "cheat", "bypass proctor"}


def evaluate_request(request: LearningRequest) -> list[str]:
    """Sequence 03 / Gate 1: validate consent, mode, topic, and safety."""

    reason_codes: list[str] = []
    if "learning_assist" not in request.learner.consent_flags:
        reason_codes.append("missing_learning_consent")
    if request.mode not in SUPPORTED_MODES:
        reason_codes.append("unsupported_mode")
    if not request.topic.strip():
        reason_codes.append("missing_topic")
    text = f"{request.topic} {request.question}".lower()
    if any(term in text for term in BLOCKED_TERMS):
        reason_codes.append("academic_integrity_risk")
    return reason_codes
