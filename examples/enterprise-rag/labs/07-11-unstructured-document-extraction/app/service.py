"""Main orchestration for the Unstructured Document Extraction lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .classifier import DocumentTypeClassifier
from .extractor import SchemaFieldExtractor
from .parsing import DocumentParser
from .policy import evaluate_request
from .review import ExtractionReviewQueue
from .schemas import (
    DocumentType,
    ExtractedField,
    ExtractionRequest,
    ExtractionResult,
)
from .validation import validate_extraction


class UnstructuredDocumentExtractionService:
    """Extract structured fields through explicit parsing, policy, and review gates."""

    def __init__(
        self,
        parser: DocumentParser | None = None,
        classifier: DocumentTypeClassifier | None = None,
        extractor: SchemaFieldExtractor | None = None,
        review_queue: ExtractionReviewQueue | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.parser = parser or DocumentParser()
        self.classifier = classifier or DocumentTypeClassifier()
        self.extractor = extractor or SchemaFieldExtractor()
        self.review_queue = review_queue or ExtractionReviewQueue()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, ExtractionResult] = {}

    def extract(self, request: ExtractionRequest) -> ExtractionResult:
        """Sequence 02-14: run one document extraction request.

        Purpose: keep the production path visible: idempotency, access policy,
        parsing/OCR, document classification, field extraction, validation,
        human review routing, audit, and stable response shape.
        """

        # Gate 0: replay prevents duplicate review packets and duplicate audit
        # writes when a caller retries the same extraction request.
        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        # Gate 1: access and schema policy runs before parsing or extraction.
        policy_errors = evaluate_request(request)
        if policy_errors:
            return self._finish(
                request,
                status="policy_denied",
                document_type=None,
                fields=[],
                reason_codes=policy_errors,
                review_packet_id=None,
            )

        # Sequence 04-06: parse text, classify document type, and extract fields.
        parsed = self.parser.parse(request.document)
        document_type = self.classifier.classify(parsed)
        fields = self.extractor.extract(parsed, request.target_schema)

        reason_codes: list[str] = []
        if parsed.extraction_mode == "empty":
            reason_codes.append("empty_document_text")
        if parsed.extraction_mode == "ocr":
            reason_codes.append("ocr_text_used")

        # Gate 2: schema and confidence validation determines whether output can
        # be accepted automatically or routed to human review.
        validation = validate_extraction(request, document_type, fields)
        reason_codes.extend(validation.reason_codes)

        if not validation.valid or "empty_document_text" in reason_codes:
            review_packet_id = self.review_queue.add(
                request.document.doc_id,
                request.target_schema,
                fields,
                reason_codes,
            )
            return self._finish(
                request,
                status="needs_review",
                document_type=document_type,
                fields=fields,
                reason_codes=reason_codes,
                review_packet_id=review_packet_id,
            )

        return self._finish(
            request,
            status="extracted",
            document_type=document_type,
            fields=fields,
            reason_codes=reason_codes,
            review_packet_id=None,
        )

    def _finish(
        self,
        request: ExtractionRequest,
        status: str,
        document_type: DocumentType | None,
        fields: list[ExtractedField],
        reason_codes: list[str],
        review_packet_id: str | None,
    ) -> ExtractionResult:
        """Sequence 13-14: audit, save idempotency result, return response."""

        event = self.audit.write(request, status, fields, reason_codes)
        result = ExtractionResult(
            request_id=request.request_id,
            status=status,
            document_type=document_type,
            fields=fields,
            reason_codes=reason_codes,
            review_packet_id=review_packet_id,
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = result
        return result
