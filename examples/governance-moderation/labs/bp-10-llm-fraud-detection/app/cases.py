"""Fraud case queue and transaction hold store."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import FraudCase


class FraudCaseQueue:
    """Store cases that need analyst review."""

    def __init__(self) -> None:
        self.cases: list[FraudCase] = []

    def add(self, case: FraudCase) -> str:
        """Sequence 09: queue a limited evidence packet for analysts."""

        self.cases.append(case)
        return case.case_id


class TransactionHoldStore:
    """Track transactions held or declined by the fraud workflow."""

    def __init__(self) -> None:
        self.held_transaction_ids: list[str] = []
        self.declined_transaction_ids: list[str] = []

    def hold(self, transaction_id: str) -> None:
        """Gate 4: prevent settlement while an analyst reviews the case."""

        self.held_transaction_ids.append(transaction_id)

    def decline(self, transaction_id: str) -> None:
        """Gate 4: record a declined transaction decision."""

        self.declined_transaction_ids.append(transaction_id)
