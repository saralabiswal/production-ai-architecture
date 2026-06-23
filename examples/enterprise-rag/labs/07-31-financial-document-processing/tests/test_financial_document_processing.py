# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import FinancialDocument, ProcessingRequest
from app.service import FinancialDocumentProcessingService


def request(*, key: str, text: str, tenant: str = "tenant_demo", groups: set[str] | None = None):
    document = FinancialDocument(
        document_id=f"doc_{key}",
        tenant_id="tenant_demo",
        source_uri=f"s3://bucket/doc_{key}.txt",
        text=text,
        classification="restricted",
        access_groups={"finance"},
    )
    return ProcessingRequest(
        request_id=f"req_{key}",
        tenant_id=tenant,
        document=document,
        requester_groups=groups if groups is not None else {"finance"},
        idempotency_key=key,
    )


class FinancialDocumentProcessingTests(unittest.TestCase):
    def test_valid_invoice_completes(self):
        service = FinancialDocumentProcessingService()

        result = service.process(request(key="k1", text="Invoice vendor: Acme Corp. Amount: $1,200."))

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.document_type, "invoice")
        self.assertEqual(result.reason_codes, ["validated"])

    def test_large_amount_routes_to_review(self):
        service = FinancialDocumentProcessingService()

        result = service.process(request(key="k1", text="Invoice vendor: Acme Corp. Amount: $150,000."))

        self.assertEqual(result.status, "needs_review")
        self.assertEqual(result.review_id, "review_1")
        self.assertIn("large_amount_review", result.reason_codes)

    def test_missing_required_field_routes_to_review(self):
        service = FinancialDocumentProcessingService()

        result = service.process(request(key="k1", text="Invoice amount: $25."))

        self.assertEqual(result.status, "needs_review")
        self.assertIn("missing:vendor", result.reason_codes)

    def test_bank_statement_extracts_account(self):
        service = FinancialDocumentProcessingService()

        result = service.process(request(key="k1", text="Bank statement account: ACC-123. Amount: $99."))

        self.assertEqual(result.status, "completed")
        self.assertEqual({field.name for field in result.fields}, {"account", "amount"})

    def test_access_policy_denies_wrong_group(self):
        service = FinancialDocumentProcessingService()

        result = service.process(request(key="k1", text="Invoice vendor: Acme. Amount: $10.", groups={"support"}))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["document_access_denied"])

    def test_unknown_document_type_routes_to_review(self):
        service = FinancialDocumentProcessingService()

        result = service.process(request(key="k1", text="Unmarked document amount: $10."))

        self.assertEqual(result.status, "needs_review")
        self.assertEqual(result.reason_codes, ["unknown_document_type"])

    def test_idempotency_replays_without_duplicate_review_or_audit(self):
        service = FinancialDocumentProcessingService()

        first = service.process(request(key="same", text="Invoice amount: $25."))
        second = service.process(request(key="same", text="Invoice amount: $25."))

        self.assertTrue(second.replayed)
        self.assertEqual(second.review_id, first.review_id)
        self.assertEqual(len(service.review.packets), 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
