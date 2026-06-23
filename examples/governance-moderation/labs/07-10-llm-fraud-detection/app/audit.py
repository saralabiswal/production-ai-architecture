"""Audit utilities for the LLM-powered Fraud Detection lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, FraudDecision, FraudSignal, LlmFraudAssessment, TransactionEvent


class AuditLog:
    """Collect terminal fraud decision events for tests and learning."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(
        self,
        event: TransactionEvent,
        decision: FraudDecision,
        signals: list[FraudSignal],
        assessment: LlmFraudAssessment,
    ) -> AuditEvent:
        """Sequence 13: persist terminal fraud evidence."""

        audit_event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            transaction_id=event.transaction_id,
            account_id=event.account.account_id,
            action=decision.action,
            reason_codes=[*decision.reason_codes, *assessment.reason_codes],
            signal_codes=[signal.code for signal in signals],
            model_version=assessment.model_version,
        )
        self.events.append(audit_event)
        return audit_event
