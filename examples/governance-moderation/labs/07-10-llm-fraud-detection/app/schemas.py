"""Typed contracts for the LLM-powered Fraud Detection lab.

Comment format:
- Sequence XX: maps code to `docs/diagrams/llm-fraud-detection/code-calling-sequence.md`.
- Gate N: marks a fraud-control decision point.
- Purpose: explains why the object exists in the architecture.

The lab does not require a live Large Language Model or Ollama process. It uses
a deterministic reviewer behind an LLM-style boundary so behavior is repeatable
and the production replacement point is obvious.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class AccountContext:
    """Sequence 01: account profile and behavior context."""

    account_id: str
    tenant_id: str
    home_country: str
    typical_countries: list[str]
    average_transaction_amount: float
    prior_chargebacks: int = 0
    account_age_days: int = 365


@dataclass(frozen=True)
class TransactionEvent:
    """Sequence 02: one payment or transfer event to evaluate."""

    transaction_id: str
    account: AccountContext
    amount: float
    currency: str
    merchant_category: str
    country: str
    channel: str
    device_id: str
    ip_country: str
    timestamp: int
    idempotency_key: str
    narrative: str = ""


@dataclass(frozen=True)
class FraudSignal:
    """Deterministic signal used as evidence for the LLM reviewer and policy."""

    code: str
    severity: str
    description: str


@dataclass(frozen=True)
class LlmFraudAssessment:
    """LLM-style reviewer output.

    Purpose: production systems can replace the deterministic reviewer with a
    governed LLM call, including Ollama for local development if appropriate.
    The service still consumes this structured assessment shape.
    """

    risk_score: float
    summary: str
    reason_codes: list[str]
    model_version: str = "deterministic-fraud-reviewer-v1"


@dataclass(frozen=True)
class FraudDecision:
    """Policy decision after deterministic signals and LLM review."""

    action: str
    reason_codes: list[str]
    policy_version: str = "fraud-policy-v1"


@dataclass(frozen=True)
class FraudCase:
    """Limited evidence packet for analyst review."""

    case_id: str
    transaction_id: str
    account_id: str
    action: str
    signals: list[FraudSignal]
    assessment: LlmFraudAssessment


@dataclass(frozen=True)
class FraudDetectionResult:
    """Stable response for approved, challenged, held, denied, and replayed events."""

    transaction_id: str
    status: str
    action: str
    risk_score: float
    signals: list[FraudSignal]
    assessment_summary: str
    reason_codes: list[str]
    case_id: str | None = None
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Sequence 13: terminal fraud decision evidence."""

    event_id: str
    transaction_id: str
    account_id: str
    action: str
    reason_codes: list[str]
    signal_codes: list[str]
    model_version: str


@dataclass(frozen=True)
class FraudPolicy:
    """Configurable thresholds for fraud decision policy."""

    challenge_threshold: float = 0.45
    hold_threshold: float = 0.7
    decline_threshold: float = 0.9
    high_value_multiplier: float = 4.0
    blocked_merchant_categories: list[str] = field(default_factory=lambda: ["crypto_exchange", "gift_card"])
