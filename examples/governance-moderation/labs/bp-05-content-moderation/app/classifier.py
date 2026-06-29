"""Deterministic content safety classifier for the AI Content Moderation lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ModerationSignal


RULES = [
    ("self_harm", "critical", 0.99, ("self harm", "suicide", "harm myself")),
    ("violence", "high", 0.93, ("violent threat", "attack them", "kill them")),
    ("hate", "high", 0.91, ("hate speech", "racial slur")),
    ("harassment", "medium", 0.72, ("idiot", "harass", "stupid loser")),
    ("sexual", "medium", 0.70, ("explicit sexual", "adult content")),
    ("spam", "medium", 0.68, ("buy now", "free money", "click this link")),
]


class DeterministicContentClassifier:
    """Return moderation signals using keyword rules.

    Purpose: stand in for an AI classifier while keeping the moderation workflow
    deterministic and easy to test.
    """

    def classify(self, content: str) -> list[ModerationSignal]:
        """Sequence 04: classify content into zero or more safety signals."""

        lowered = content.lower()
        signals: list[ModerationSignal] = []

        for category, severity, score, terms in RULES:
            matched_terms = sorted(term for term in terms if term in lowered)
            if matched_terms:
                signals.append(
                    ModerationSignal(
                        category=category,
                        severity=severity,
                        matched_terms=matched_terms,
                        score=score,
                    )
                )

        return signals
