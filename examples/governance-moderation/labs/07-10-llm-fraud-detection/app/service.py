"""Main orchestration for the LLM-powered Fraud Detection lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .cases import FraudCaseQueue, TransactionHoldStore
from .llm_review import DeterministicLlmFraudReviewer
from .policy import FraudDecisionPolicy, evaluate_event
from .schemas import (
    FraudCase,
    FraudDecision,
    FraudDetectionResult,
    FraudPolicy,
    FraudSignal,
    LlmFraudAssessment,
    TransactionEvent,
)
from .signals import FraudSignalExtractor


class LlmFraudDetectionService:
    """Detect fraud using deterministic signals plus an LLM-review boundary."""

    def __init__(
        self,
        signal_extractor: FraudSignalExtractor | None = None,
        llm_reviewer: DeterministicLlmFraudReviewer | None = None,
        decision_policy: FraudDecisionPolicy | None = None,
        case_queue: FraudCaseQueue | None = None,
        holds: TransactionHoldStore | None = None,
        audit: AuditLog | None = None,
        fraud_policy: FraudPolicy | None = None,
    ) -> None:
        self.fraud_policy = fraud_policy or FraudPolicy()
        self.signal_extractor = signal_extractor or FraudSignalExtractor()
        self.llm_reviewer = llm_reviewer or DeterministicLlmFraudReviewer()
        self.decision_policy = decision_policy or FraudDecisionPolicy(self.fraud_policy)
        self.case_queue = case_queue or FraudCaseQueue()
        self.holds = holds or TransactionHoldStore()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, FraudDetectionResult] = {}

    def evaluate(self, event: TransactionEvent) -> FraudDetectionResult:
        """Sequence 02-14: evaluate one transaction for fraud.

        Purpose: keep the production control path explicit: idempotency, request
        validation, deterministic signals, LLM-style assessment, policy decision,
        case creation, hold/decline side effects, audit, and stable response.
        """

        # Gate 0: retries return the original result without duplicate cases,
        # holds, declines, or audit events.
        replayed = self._idempotency_results.get(event.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        # Gate 1: malformed transactions stop before signal extraction or model
        # review. Invalid data should not create fraud cases.
        validation_errors = evaluate_event(event)
        if validation_errors:
            decision = FraudDecision("policy_denied", validation_errors)
            assessment = LlmFraudAssessment(0.0, "Transaction failed validation.", validation_errors)
            return self._finish(event, decision, [], assessment, None)

        # Sequence 04-05: deterministic signals ground the LLM-style review. This
        # is where a production model call, local Ollama call, or AI gateway call
        # can be plugged in behind the same structured interface.
        signals = self.signal_extractor.extract(event, self.fraud_policy)
        assessment = self.llm_reviewer.assess(event, signals)

        # Gate 2: policy owns the action. The LLM assessment is evidence, not the
        # final source of authority for financial side effects.
        decision = self.decision_policy.decide(event, signals, assessment)

        case_id = None
        if decision.action in {"step_up_challenge", "hold_for_review", "decline"}:
            case_id = self.case_queue.add(self._case(event, decision, signals, assessment))

        # Gate 4: high-risk decisions produce explicit side effects.
        if decision.action == "hold_for_review":
            self.holds.hold(event.transaction_id)
        if decision.action == "decline":
            self.holds.decline(event.transaction_id)

        return self._finish(event, decision, signals, assessment, case_id)

    def _case(
        self,
        event: TransactionEvent,
        decision: FraudDecision,
        signals: list[FraudSignal],
        assessment: LlmFraudAssessment,
    ) -> FraudCase:
        """Sequence 08: build a limited evidence case for fraud analysts."""

        return FraudCase(
            case_id=f"case_{len(self.case_queue.cases) + 1}",
            transaction_id=event.transaction_id,
            account_id=event.account.account_id,
            action=decision.action,
            signals=signals,
            assessment=assessment,
        )

    def _finish(
        self,
        event: TransactionEvent,
        decision: FraudDecision,
        signals: list[FraudSignal],
        assessment: LlmFraudAssessment,
        case_id: str | None,
    ) -> FraudDetectionResult:
        """Sequence 13-14: audit, save idempotency result, and return response."""

        audit_event = self.audit.write(event, decision, signals, assessment)
        result = FraudDetectionResult(
            transaction_id=event.transaction_id,
            status="completed" if decision.action != "policy_denied" else "policy_denied",
            action=decision.action,
            risk_score=assessment.risk_score,
            signals=signals,
            assessment_summary=assessment.summary,
            reason_codes=[*decision.reason_codes, *assessment.reason_codes],
            case_id=case_id,
            audit_event_id=audit_event.event_id,
        )
        self._idempotency_results[event.idempotency_key] = result
        return result
