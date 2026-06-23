"""Deterministic fraud signal extraction."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import FraudPolicy, FraudSignal, TransactionEvent


class FraudSignalExtractor:
    """Extract deterministic signals before LLM-style review."""

    def extract(self, event: TransactionEvent, policy: FraudPolicy) -> list[FraudSignal]:
        """Sequence 04: create fraud signals from transaction and account context.

        Purpose: production systems should combine deterministic controls with
        model reasoning. These signals give the reviewer grounded evidence and
        give policy reliable hard facts.
        """

        signals: list[FraudSignal] = []
        account = event.account

        if event.amount >= account.average_transaction_amount * policy.high_value_multiplier:
            signals.append(
                FraudSignal(
                    "amount_outlier",
                    "high",
                    "Transaction amount is far above the account average.",
                )
            )

        if event.country not in account.typical_countries:
            signals.append(
                FraudSignal(
                    "new_country",
                    "medium",
                    "Transaction country is not typical for the account.",
                )
            )

        if event.ip_country != event.country:
            signals.append(
                FraudSignal(
                    "ip_country_mismatch",
                    "medium",
                    "IP country differs from transaction country.",
                )
            )

        if event.merchant_category in policy.blocked_merchant_categories:
            signals.append(
                FraudSignal(
                    "risky_merchant_category",
                    "high",
                    "Merchant category is commonly abused in fraud workflows.",
                )
            )

        if account.prior_chargebacks >= 2:
            signals.append(
                FraudSignal(
                    "prior_chargebacks",
                    "medium",
                    "Account has multiple prior chargebacks.",
                )
            )

        if account.account_age_days < 14 and event.amount > 500:
            signals.append(
                FraudSignal(
                    "new_account_high_value",
                    "high",
                    "New account is attempting a high-value transaction.",
                )
            )

        return signals
