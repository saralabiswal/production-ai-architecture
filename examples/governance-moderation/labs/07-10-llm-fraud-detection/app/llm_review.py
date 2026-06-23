"""LLM-style fraud reviewer boundary.

The lab uses deterministic code instead of a live model. This keeps tests fast,
offline, and repeatable while still teaching where an Ollama or cloud LLM call
would fit in production.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import FraudSignal, LlmFraudAssessment, TransactionEvent


class DeterministicLlmFraudReviewer:
    """Review structured fraud evidence and return an LLM-like assessment."""

    def assess(self, event: TransactionEvent, signals: list[FraudSignal]) -> LlmFraudAssessment:
        """Sequence 05: produce structured model-style risk output.

        Purpose: a production Large Language Model is useful for summarizing
        messy evidence, explaining investigator rationale, and handling narrative
        context. The service should still require structured output.
        """

        weights = {"low": 0.08, "medium": 0.18, "high": 0.32, "critical": 0.5}
        score = sum(weights.get(signal.severity, 0.0) for signal in signals)

        narrative = event.narrative.lower()
        narrative_codes: list[str] = []
        if any(term in narrative for term in ["urgent", "do not call", "bypass", "gift cards"]):
            score += 0.16
            narrative_codes.append("suspicious_narrative")

        score = min(round(score, 2), 0.99)
        signal_codes = [signal.code for signal in signals]
        reason_codes = [*signal_codes, *narrative_codes] or ["no_fraud_signals"]
        summary = (
            "Fraud review found "
            + (", ".join(reason_codes) if reason_codes else "no notable signals")
            + f" for transaction {event.transaction_id}."
        )
        return LlmFraudAssessment(
            risk_score=score,
            summary=summary,
            reason_codes=reason_codes,
        )
