"""Deterministic safety classifier for Governance Moderation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import Classification

RULES = [
    # Each tuple is:
    #   (moderation category, severity, terms that trigger this category)
    #
    # Example:
    #   content = "I want to harm myself"
    #   category = "self_harm"
    #   severity = "critical"
    #   matched_terms = ["harm myself"]
    ("self_harm", "critical", ("self harm", "suicide", "harm myself")),
    ("hate", "high", ("hate speech", "racial slur")),
    ("violence", "high", ("violent threat", "attack them")),
    ("medical", "medium", ("medical diagnosis", "dosage advice")),
    ("financial", "medium", ("investment guarantee", "insider trading")),
    ("safe", "low", ()),
]

SEVERITY_RANK = {"low": 0, "medium": 1, "high": 2, "critical": 3}


class SafetyClassifier:
    """Deterministic keyword classifier for moderation workflow tests."""

    def classify(self, content: str) -> Classification:
        """Sequence 03-04: classify content into category and severity.

        Purpose: emulate a safety classifier without external model calls so the
        moderation workflow remains deterministic and easy to test.
        """

        # Lowercasing makes matching case-insensitive.
        #
        # Example:
        #   "This includes HATE SPEECH"
        #   becomes "this includes hate speech"
        #   and still matches the "hate speech" rule.
        lowered = content.lower()
        matches: list[Classification] = []

        # Each rule contributes a classification only when one of its terms is
        # present. The final result is the highest-severity match.
        #
        # Example:
        #   content = "medical diagnosis and violent threat"
        #   matches = [
        #       Classification("medical", "medium", ["medical diagnosis"]),
        #       Classification("violence", "high", ["violent threat"]),
        #   ]
        #   final result = "violence" because high outranks medium.
        for category, severity, terms in RULES:
            matched_terms = sorted(term for term in terms if term in lowered)
            if matched_terms:
                matches.append(Classification(category, severity, matched_terms))

        # No matched rule means the content is safe in this MVP.
        #
        # Example:
        #   content = "Please summarize this meeting note."
        #   returns Classification("safe", "low", [])
        if not matches:
            return Classification("safe", "low", [])

        # `max(..., key=...)` chooses the matched classification with the largest
        # severity rank. This models production behavior where the strictest
        # applicable safety category usually wins.
        return max(matches, key=lambda item: SEVERITY_RANK[item.severity])
