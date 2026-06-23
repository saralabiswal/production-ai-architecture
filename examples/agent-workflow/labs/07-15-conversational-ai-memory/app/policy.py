"""Memory consent and safety policy."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import MemoryDecision, MemoryRequest

SENSITIVE_TERMS = {"ssn", "password", "medical diagnosis", "credit card"}


def evaluate_request(request: MemoryRequest) -> list[str]:
    """Sequence 02 / Gate 1: validate memory consent before durable memory use."""

    if request.delete_memory:
        return []
    if "memory_enabled" not in request.consent_flags:
        return ["missing_memory_consent"]
    return []


def decide_memory_write(request: MemoryRequest) -> MemoryDecision:
    """Sequence 07 / Gate 3: decide whether this turn can become durable memory."""

    text = request.message.lower()
    if any(term in text for term in SENSITIVE_TERMS):
        return MemoryDecision(False, None, None, ["sensitive_memory_blocked"])
    if "remember that" in text:
        memory_text = request.message.split("remember that", 1)[1].strip(" .")
        return MemoryDecision(True, "explicit_preference", memory_text, ["explicit_memory_request"])
    if "i prefer" in text:
        return MemoryDecision(True, "preference", request.message.strip(), ["preference_detected"])
    return MemoryDecision(False, None, None, ["no_memory_write"])
