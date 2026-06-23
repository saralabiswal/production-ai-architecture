# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import RagRequest
from app.service import ConflictingSourceRagService


def request(*, key: str, question: str = "What is the refund window?", groups: set[str] | None = None):
    return RagRequest(
        request_id=f"req_{key}",
        tenant_id="tenant_demo",
        question=question,
        user_groups=groups if groups is not None else {"support"},
        idempotency_key=key,
    )


class ConflictingSourceRagTests(unittest.TestCase):
    def test_conflicting_sources_return_needs_review(self):
        service = ConflictingSourceRagService()

        result = service.answer(request(key="k1"))

        self.assertEqual(result.status, "needs_review")
        self.assertEqual(result.reason_codes, ["conflicting_claims_detected"])
        self.assertIn("doc_policy_current", result.citations)
        self.assertIn("doc_policy_legacy", result.citations)

    def test_single_claim_answers_normally(self):
        service = ConflictingSourceRagService()

        result = service.answer(request(key="k1", question="What is express shipping speed?"))

        self.assertEqual(result.status, "answered")
        self.assertIn("2 business days", result.answer)
        self.assertEqual(result.reason_codes, ["claims_agree"])

    def test_permissions_exclude_legal_only_source(self):
        service = ConflictingSourceRagService()

        result = service.answer(request(key="k1", groups={"support"}))

        self.assertNotIn("doc_legal_only", result.citations)

    def test_legal_user_can_retrieve_legal_source(self):
        service = ConflictingSourceRagService()

        result = service.answer(request(key="k1", groups={"legal"}))

        self.assertEqual(result.status, "answered")
        self.assertEqual(result.citations, ["doc_legal_only"])

    def test_no_access_groups_are_denied(self):
        service = ConflictingSourceRagService()

        result = service.answer(request(key="k1", groups=set()))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["missing_access_groups"])

    def test_no_evidence_returns_no_answer(self):
        service = ConflictingSourceRagService()

        result = service.answer(request(key="k1", question="What is the cafeteria menu?"))

        self.assertEqual(result.status, "no_answer")
        self.assertEqual(result.citations, [])

    def test_idempotency_replays_without_duplicate_audit(self):
        service = ConflictingSourceRagService()

        first = service.answer(request(key="same"))
        second = service.answer(request(key="same"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.status, first.status)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
