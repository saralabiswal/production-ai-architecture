"""Fraud decision policy."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import FraudDecision, FraudPolicy, FraudSignal, LlmFraudAssessment, TransactionEvent


def evaluate_event(event: TransactionEvent) -> list[str]:
    """Sequence 03 / Gate 1: validate transaction shape before scoring."""

    reason_codes: list[str] = []
    if event.amount <= 0:
        reason_codes.append("invalid_amount")
    if not event.currency:
        reason_codes.append("missing_currency")
    if not event.transaction_id:
        reason_codes.append("missing_transaction_id")
    if not event.account.account_id:
        reason_codes.append("missing_account_id")
    return reason_codes


class FraudDecisionPolicy:
    """Convert model-style assessment and hard signals into an action."""

    def __init__(self, policy: FraudPolicy | None = None) -> None:
        self.policy = policy or FraudPolicy()

    def decide(
        self,
        event: TransactionEvent,
        signals: list[FraudSignal],
        assessment: LlmFraudAssessment,
    ) -> FraudDecision:
        """Sequence 06 / Gate 2: choose approve, challenge, hold, or decline.

        Purpose: the LLM reviewer does not directly decide side effects. Policy
        owns the decision threshold and can override model output for hard rules.
        """

        signal_codes = {signal.code for signal in signals}
        if "risky_merchant_category" in signal_codes and "amount_outlier" in signal_codes:
            return FraudDecision("decline", ["hard_rule_risky_merchant_amount"])

        if assessment.risk_score >= self.policy.decline_threshold:
            return FraudDecision("decline", ["risk_score_decline"])
        if assessment.risk_score >= self.policy.hold_threshold:
            return FraudDecision("hold_for_review", ["risk_score_hold"])
        if assessment.risk_score >= self.policy.challenge_threshold:
            return FraudDecision("step_up_challenge", ["risk_score_challenge"])

        return FraudDecision("approve", ["low_risk"])
