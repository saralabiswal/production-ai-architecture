"""Production reference sketch for LLM-powered fraud detection.

This file is intentionally not wired into the lab tests. It shows the
production boundaries that replace the in-memory MVP pieces.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class FeatureVector:
    """Versioned fraud features for one transaction."""

    transaction_features: dict[str, float | str]
    account_features: dict[str, float | str]
    device_features: dict[str, float | str]
    feature_version: str


@dataclass(frozen=True)
class ModelAssessment:
    """Structured output required from an LLM reviewer."""

    risk_score: float
    summary: str
    reason_codes: list[str]
    model_version: str


class FeatureStore(Protocol):
    """Production boundary for online fraud features."""

    def get_features(self, transaction_id: str, account_id: str) -> FeatureVector:
        """Return online features with freshness metadata."""


class LlmReviewer(Protocol):
    """Production boundary for local Ollama, AI gateway, or cloud LLM review."""

    def assess(self, transaction: dict, features: FeatureVector, signals: list[dict]) -> ModelAssessment:
        """Return structured assessment; never return free-form-only output."""


class DecisionPolicyEngine(Protocol):
    """Production boundary for fraud action policy."""

    def decide(self, transaction: dict, features: FeatureVector, assessment: ModelAssessment) -> dict:
        """Return approve, challenge, hold, or decline with reason codes."""


class FraudCaseSystem(Protocol):
    """Production boundary for analyst cases."""

    def create_case(self, evidence: dict) -> str:
        """Create an analyst case with limited, traceable evidence."""


class PaymentControlSystem(Protocol):
    """Production boundary for financial side effects."""

    def step_up_challenge(self, transaction_id: str, idempotency_key: str) -> str:
        """Start a customer verification challenge."""

    def hold_transaction(self, transaction_id: str, idempotency_key: str) -> str:
        """Hold settlement while review is pending."""

    def decline_transaction(self, transaction_id: str, idempotency_key: str) -> str:
        """Decline transaction according to policy."""


class FraudAuditSink(Protocol):
    """Production boundary for fraud decision audit evidence."""

    def write(self, event: dict) -> None:
        """Persist policy, feature, model, decision, case, and side-effect evidence."""


# Example production control path:
#
# 1. Validate transaction event and idempotency key.
# 2. Read online features from the feature store.
# 3. Compute deterministic fraud signals and hard-rule facts.
# 4. Send redacted structured evidence to an LLM reviewer.
# 5. Validate the reviewer output schema and model version.
# 6. Run decision policy; do not let the model directly apply financial actions.
# 7. Create analyst case for challenge, hold, or decline decisions.
# 8. Apply idempotent payment side effects.
# 9. Write audit with feature version, model version, policy version, reason codes, and trace ID.
