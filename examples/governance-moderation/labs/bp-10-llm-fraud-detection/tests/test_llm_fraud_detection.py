# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import AccountContext, TransactionEvent
from app.service import LlmFraudDetectionService


def account(
    *,
    average_transaction_amount: float = 100.0,
    typical_countries: list[str] | None = None,
    prior_chargebacks: int = 0,
    account_age_days: int = 365,
) -> AccountContext:
    return AccountContext(
        account_id="acct_1",
        tenant_id="bank_demo",
        home_country="US",
        typical_countries=typical_countries or ["US"],
        average_transaction_amount=average_transaction_amount,
        prior_chargebacks=prior_chargebacks,
        account_age_days=account_age_days,
    )


def transaction(
    *,
    amount: float = 50.0,
    merchant_category: str = "grocery",
    country: str = "US",
    ip_country: str = "US",
    narrative: str = "",
    idempotency_key: str = "idem_1",
    account_context: AccountContext | None = None,
) -> TransactionEvent:
    return TransactionEvent(
        transaction_id=f"txn_{idempotency_key}",
        account=account_context or account(),
        amount=amount,
        currency="USD",
        merchant_category=merchant_category,
        country=country,
        channel="card_not_present",
        device_id="device_1",
        ip_country=ip_country,
        timestamp=20240601,
        idempotency_key=idempotency_key,
        narrative=narrative,
    )


class LlmFraudDetectionTests(unittest.TestCase):
    def test_low_risk_transaction_is_approved_without_case(self):
        service = LlmFraudDetectionService()

        result = service.evaluate(transaction())

        self.assertEqual(result.action, "approve")
        self.assertEqual(result.reason_codes, ["low_risk", "no_fraud_signals"])
        self.assertIsNone(result.case_id)
        self.assertEqual(service.case_queue.cases, [])

    def test_amount_outlier_and_new_country_trigger_step_up_challenge(self):
        service = LlmFraudDetectionService()

        result = service.evaluate(
            transaction(amount=500, country="CA", ip_country="CA", narrative="Customer traveling")
        )

        self.assertEqual(result.action, "step_up_challenge")
        self.assertEqual(result.case_id, "case_1")
        self.assertIn("amount_outlier", [signal.code for signal in result.signals])
        self.assertIn("new_country", [signal.code for signal in result.signals])

    def test_high_risk_score_holds_transaction_for_review(self):
        service = LlmFraudDetectionService()
        risky_account = account(average_transaction_amount=100)

        result = service.evaluate(
            transaction(
                amount=700,
                country="CA",
                ip_country="US",
                narrative="Urgent request, do not call customer",
                account_context=risky_account,
            )
        )

        self.assertEqual(result.action, "hold_for_review")
        self.assertEqual(result.case_id, "case_1")
        self.assertEqual(service.holds.held_transaction_ids, [result.transaction_id])

    def test_hard_rule_declines_risky_merchant_amount_combination(self):
        service = LlmFraudDetectionService()

        result = service.evaluate(transaction(amount=900, merchant_category="gift_card"))

        self.assertEqual(result.action, "decline")
        self.assertEqual(result.reason_codes[0], "hard_rule_risky_merchant_amount")
        self.assertEqual(service.holds.declined_transaction_ids, [result.transaction_id])

    def test_invalid_transaction_is_denied_before_case_creation(self):
        service = LlmFraudDetectionService()

        result = service.evaluate(transaction(amount=0))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.action, "policy_denied")
        self.assertEqual(result.reason_codes, ["invalid_amount", "invalid_amount"])
        self.assertIsNone(result.case_id)
        self.assertEqual(service.case_queue.cases, [])

    def test_new_account_high_value_signal_routes_to_challenge(self):
        service = LlmFraudDetectionService()
        new_account = account(account_age_days=3)

        result = service.evaluate(transaction(amount=600, account_context=new_account))

        self.assertEqual(result.action, "step_up_challenge")
        self.assertIn("new_account_high_value", [signal.code for signal in result.signals])

    def test_idempotency_replays_without_duplicate_case_hold_or_audit(self):
        service = LlmFraudDetectionService()

        first = service.evaluate(
            transaction(
                amount=700,
                country="CA",
                ip_country="US",
                narrative="Urgent request, do not call customer",
                idempotency_key="same_key",
            )
        )
        second = service.evaluate(
            transaction(
                amount=700,
                country="CA",
                ip_country="US",
                narrative="Urgent request, do not call customer",
                idempotency_key="same_key",
            )
        )

        self.assertTrue(second.replayed)
        self.assertEqual(second.case_id, first.case_id)
        self.assertEqual(len(service.case_queue.cases), 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
