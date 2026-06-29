# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import ExtractionRequest, SourceDocument
from app.service import UnstructuredDocumentExtractionService


def document(
    text: str,
    *,
    doc_id: str = "doc_1",
    title: str = "Document",
    classification: str = "internal",
    acl_groups: list[str] | None = None,
    metadata: dict[str, str] | None = None,
) -> SourceDocument:
    return SourceDocument(
        doc_id=doc_id,
        title=title,
        source_uri=f"sharepoint://docs/{doc_id}",
        content_type="application/pdf",
        raw_text=text,
        acl_groups=acl_groups or ["finance"],
        classification=classification,
        metadata=metadata or {},
    )


def request(
    doc: SourceDocument,
    *,
    schema: str = "invoice",
    groups: list[str] | None = None,
    allowed_classifications: list[str] | None = None,
    idempotency_key: str = "idem_1",
    min_confidence: float = 0.75,
) -> ExtractionRequest:
    return ExtractionRequest(
        request_id=f"req_{idempotency_key}",
        document=doc,
        target_schema=schema,
        requester_groups=groups or ["finance"],
        allowed_classifications=allowed_classifications or ["internal"],
        idempotency_key=idempotency_key,
        min_confidence=min_confidence,
    )


def field_map(result):
    return {field.name: field.value for field in result.fields}


class UnstructuredDocumentExtractionTests(unittest.TestCase):
    def test_invoice_is_extracted_with_required_fields(self):
        service = UnstructuredDocumentExtractionService()
        doc = document(
            "Invoice Vendor: Acme Supplies. Invoice Number: INV-100. "
            "Total: $1250.00. Due Date: 2024-07-31."
        )

        result = service.extract(request(doc))

        self.assertEqual(result.status, "extracted")
        self.assertEqual(result.document_type.name, "invoice")
        self.assertEqual(field_map(result)["vendor"], "Acme Supplies")
        self.assertEqual(field_map(result)["invoice_total"], "1250.00")
        self.assertIsNone(result.review_packet_id)

    def test_scanned_invoice_uses_ocr_text(self):
        service = UnstructuredDocumentExtractionService()
        doc = document(
            "",
            metadata={
                "ocr_text": "Invoice Vendor: ScanCo. Invoice Number: INV-200. Total: $99.50. Due Date: 2024-08-15."
            },
        )

        result = service.extract(request(doc))

        self.assertEqual(result.status, "extracted")
        self.assertIn("ocr_text_used", result.reason_codes)
        self.assertEqual(field_map(result)["vendor"], "ScanCo")

    def test_missing_required_field_routes_to_review(self):
        service = UnstructuredDocumentExtractionService()
        doc = document("Invoice Vendor: Acme. Invoice Number: INV-300. Total: $42.00.")

        result = service.extract(request(doc))

        self.assertEqual(result.status, "needs_review")
        self.assertEqual(result.review_packet_id, "review_1")
        self.assertIn("missing_due_date", result.reason_codes)

    def test_low_confidence_total_routes_to_review(self):
        service = UnstructuredDocumentExtractionService()
        doc = document(
            "Invoice Vendor: Acme. Invoice Number: INV-400. "
            "Total: $450.00 approximately. Due Date: 2024-09-01."
        )

        result = service.extract(request(doc))

        self.assertEqual(result.status, "needs_review")
        self.assertIn("low_confidence_invoice_total", result.reason_codes)

    def test_contract_extraction_uses_contract_schema(self):
        service = UnstructuredDocumentExtractionService()
        doc = document(
            "Service Agreement. Parties: Acme Corp and Beta LLC. "
            "Effective Date: 2024-06-01. Termination Notice: 30 days.",
            acl_groups=["legal"],
        )

        result = service.extract(request(doc, schema="contract", groups=["legal"]))

        self.assertEqual(result.status, "extracted")
        self.assertEqual(result.document_type.name, "contract")
        self.assertEqual(field_map(result)["parties"], "Acme Corp and Beta LLC")

    def test_access_denied_before_parsing(self):
        service = UnstructuredDocumentExtractionService()
        doc = document(
            "Invoice Vendor: Secret. Invoice Number: INV-500. Total: $1. Due Date: 2024-10-01.",
            classification="restricted",
        )

        result = service.extract(request(doc, allowed_classifications=["internal"]))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["classification_not_allowed"])
        self.assertEqual(service.review_queue.items, [])

    def test_idempotency_replays_without_duplicate_review_or_audit(self):
        service = UnstructuredDocumentExtractionService()
        doc = document("Invoice Vendor: Acme. Invoice Number: INV-600. Total: $42.00.")

        first = service.extract(request(doc, idempotency_key="same_key"))
        second = service.extract(request(doc, idempotency_key="same_key"))

        self.assertEqual(first.status, "needs_review")
        self.assertTrue(second.replayed)
        self.assertEqual(second.review_packet_id, first.review_packet_id)
        self.assertEqual(len(service.review_queue.items), 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
