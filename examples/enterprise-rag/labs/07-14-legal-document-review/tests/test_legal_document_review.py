# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import LegalDocument, LegalReviewRequest
from app.service import LegalDocumentReviewService


def document(body: str, *, classification="restricted", acl_groups=None):
    return LegalDocument(
        doc_id="doc_1",
        title="MSA",
        body=body,
        jurisdiction="US",
        contract_type="msa",
        acl_groups=acl_groups or ["legal"],
        classification=classification,
    )


def request(doc, *, groups=None, classifications=None, counsel=True, key="idem_1"):
    return LegalReviewRequest(
        request_id=f"req_{key}",
        document=doc,
        requester_groups=groups or ["legal"],
        allowed_classifications=classifications or ["restricted"],
        idempotency_key=key,
        require_counsel_review=counsel,
    )


class LegalDocumentReviewTests(unittest.TestCase):
    def test_risky_liability_clause_creates_counsel_review(self):
        service = LegalDocumentReviewService()
        doc = document("Liability Cap: unlimited liability. Governing Law: California.")

        result = service.review(request(doc))

        self.assertEqual(result.status, "needs_counsel_review")
        self.assertEqual(result.review_packet_id, "review_1")
        self.assertEqual(result.findings[0].code, "liability_cap_risk")
        self.assertIn("liability_cap_rule", result.citations)

    def test_clean_contract_still_requires_counsel_review(self):
        service = LegalDocumentReviewService()
        doc = document("Liability Cap: fees paid in last 12 months. Termination: 30 days notice.")

        result = service.review(request(doc))

        self.assertEqual(result.status, "needs_counsel_review")
        self.assertEqual(result.findings, [])
        self.assertEqual(result.reason_codes, ["counsel_review_required"])

    def test_access_denied_before_clause_extraction(self):
        service = LegalDocumentReviewService()
        doc = document("Liability Cap: unlimited liability.")

        result = service.review(request(doc, groups=["sales"]))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["acl_group_not_allowed"])
        self.assertEqual(service.review_queue.items, [])

    def test_classification_denied(self):
        service = LegalDocumentReviewService()
        doc = document("Liability Cap: fees paid.", classification="highly_restricted")

        result = service.review(request(doc, classifications=["restricted"]))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["classification_not_allowed"])

    def test_counsel_review_flag_cannot_be_disabled(self):
        service = LegalDocumentReviewService()
        doc = document("Liability Cap: fees paid.")

        result = service.review(request(doc, counsel=False))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["counsel_review_required"])

    def test_no_clauses_routes_to_review(self):
        service = LegalDocumentReviewService()
        doc = document("This document has unstructured legal text without labeled clauses.")

        result = service.review(request(doc))

        self.assertEqual(result.status, "needs_review")
        self.assertEqual(result.reason_codes, ["no_clauses_extracted"])

    def test_idempotency_replays_without_duplicate_review_or_audit(self):
        service = LegalDocumentReviewService()
        doc = document("Liability Cap: unlimited liability.")

        first = service.review(request(doc, key="same_key"))
        second = service.review(request(doc, key="same_key"))

        self.assertEqual(first.status, "needs_counsel_review")
        self.assertTrue(second.replayed)
        self.assertEqual(len(service.review_queue.items), 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
