# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import DocumentQuestion, EnterpriseDocument, UserContext
from app.service import EnterpriseDocumentQaService


def user(
    groups: list[str] | None = None,
    allowed_classifications: list[str] | None = None,
) -> UserContext:
    return UserContext(
        user_id="usr_1",
        tenant_id="tnt_acme",
        groups=groups or ["employees"],
        allowed_classifications=allowed_classifications or ["public", "internal"],
    )


def question(
    text: str,
    *,
    groups: list[str] | None = None,
    allowed_classifications: list[str] | None = None,
    filters: dict[str, str] | None = None,
    min_updated_at: int = 0,
    idempotency_key: str = "idem_1",
    top_k: int = 3,
) -> DocumentQuestion:
    return DocumentQuestion(
        request_id=f"req_{idempotency_key}",
        question=text,
        user=user(groups, allowed_classifications),
        idempotency_key=idempotency_key,
        filters=filters or {},
        min_updated_at=min_updated_at,
        top_k=top_k,
    )


def service_with_docs(*documents: EnterpriseDocument) -> EnterpriseDocumentQaService:
    service = EnterpriseDocumentQaService()
    service.ingest(list(documents))
    return service


class EnterpriseDocumentQaTests(unittest.TestCase):
    def test_answer_uses_accessible_document_and_citation(self):
        service = service_with_docs(
            EnterpriseDocument(
                doc_id="it_reset",
                title="IT Password Reset Policy",
                body="Password reset requires manager approval.",
                acl_groups=["employees"],
                source_uri="sharepoint://it/reset",
                updated_at=20240601,
                metadata={"department": "it"},
            )
        )

        answer = service.answer(question("How does password reset approval work?"))

        self.assertEqual(answer.status, "answered")
        self.assertEqual(answer.citations[0].doc_id, "it_reset")
        self.assertIn("manager approval", answer.answer)
        self.assertEqual(answer.denied_chunk_count, 0)

    def test_access_control_counts_denied_matching_chunks_without_leaking_text(self):
        service = service_with_docs(
            EnterpriseDocument(
                doc_id="public_merger",
                title="Public Merger FAQ",
                body="Merger plan public timeline is available after announcement.",
                acl_groups=["employees"],
                source_uri="kb://merger/public",
                updated_at=20240501,
                classification="internal",
            ),
            EnterpriseDocument(
                doc_id="exec_merger",
                title="Executive Merger Plan",
                body="Merger plan confidential target price is 42 dollars.",
                acl_groups=["executives"],
                source_uri="kb://merger/exec",
                updated_at=20240601,
                classification="restricted",
            ),
        )

        answer = service.answer(question("merger plan", top_k=5))

        self.assertEqual(answer.status, "answered")
        self.assertEqual([citation.doc_id for citation in answer.citations], ["public_merger"])
        self.assertEqual(answer.denied_chunk_count, 1)
        self.assertNotIn("42 dollars", answer.answer)

    def test_metadata_filter_selects_department_document(self):
        service = service_with_docs(
            EnterpriseDocument(
                "hr_policy",
                "HR Leave Policy",
                "Leave balance is shown in the HR portal.",
                ["employees"],
                "sharepoint://hr/leave",
                20240501,
                metadata={"department": "hr"},
            ),
            EnterpriseDocument(
                "it_policy",
                "IT Leave Calendar",
                "Leave calendar integration is managed by IT.",
                ["employees"],
                "sharepoint://it/calendar",
                20240601,
                metadata={"department": "it"},
            ),
        )

        answer = service.answer(question("leave policy portal", filters={"department": "hr"}))

        self.assertEqual(answer.status, "answered")
        self.assertEqual(answer.citations[0].doc_id, "hr_policy")

    def test_stale_evidence_routes_to_review(self):
        service = service_with_docs(
            EnterpriseDocument(
                "old_policy",
                "Old Travel Policy",
                "Travel reimbursement requires manager approval.",
                ["employees"],
                "sharepoint://travel/old",
                20230101,
            )
        )

        answer = service.answer(question("travel reimbursement approval", min_updated_at=20240101))

        self.assertEqual(answer.status, "needs_review")
        self.assertEqual(answer.reason_codes, ["stale_evidence"])
        self.assertEqual(answer.stale_chunk_ids, ["old_policy#chunk-1"])

    def test_conflicting_refund_sources_route_to_review(self):
        service = service_with_docs(
            EnterpriseDocument(
                "refund_old",
                "Old Refund Policy",
                "The refund window is 30 days.",
                ["employees"],
                "sharepoint://refund/old",
                20240101,
            ),
            EnterpriseDocument(
                "refund_new",
                "New Refund Policy",
                "The refund window is 45 days.",
                ["employees"],
                "sharepoint://refund/new",
                20240601,
            ),
        )

        answer = service.answer(question("refund window days", top_k=5))

        self.assertEqual(answer.status, "needs_review")
        self.assertTrue(answer.conflict_detected)
        self.assertEqual(answer.reason_codes, ["conflicting_evidence"])
        self.assertEqual(len(answer.citations), 2)

    def test_no_accessible_source_returns_no_answer(self):
        service = service_with_docs(
            EnterpriseDocument(
                "legal_hold",
                "Legal Hold Memo",
                "Discovery hold policy covers merger plan documents.",
                ["legal"],
                "sharepoint://legal/hold",
                20240601,
                classification="restricted",
            )
        )

        answer = service.answer(question("merger plan policy"))

        self.assertEqual(answer.status, "no_answer")
        self.assertEqual(answer.reason_codes, ["no_accessible_evidence"])
        self.assertEqual(answer.denied_chunk_count, 1)
        self.assertEqual(answer.citations, [])

    def test_idempotency_replays_original_answer_without_new_audit_event(self):
        service = service_with_docs(
            EnterpriseDocument(
                "benefits",
                "Benefits Policy",
                "Benefits enrollment opens in November.",
                ["employees"],
                "sharepoint://hr/benefits",
                20240601,
            )
        )

        first = service.answer(question("benefits enrollment", idempotency_key="same_key"))
        second = service.answer(question("benefits enrollment", idempotency_key="same_key"))

        self.assertEqual(first.status, "answered")
        self.assertTrue(second.replayed)
        self.assertEqual(second.answer, first.answer)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
