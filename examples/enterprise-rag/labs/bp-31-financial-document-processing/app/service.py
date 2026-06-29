"""Main orchestration for financial document processing."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .classifier import DocumentClassifier
from .extraction import FieldExtractor
from .policy import evaluate_request
from .review import ReviewQueue
from .schemas import ProcessingRequest, ProcessingResponse
from .validation import FinancialValidator


class FinancialDocumentProcessingService:
    """Policy, classify, extract, validate, review, audit, replay."""

    def __init__(
        self,
        review: ReviewQueue | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.classifier = DocumentClassifier()
        self.extractor = FieldExtractor()
        self.validator = FinancialValidator()
        self.review = review or ReviewQueue()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, ProcessingResponse] = {}

    def process(self, request: ProcessingRequest) -> ProcessingResponse:
        """Sequence 01-08: run governed document extraction."""

        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        policy_errors = evaluate_request(request)
        if policy_errors:
            return self._finish(request, "policy_denied", None, [], None, policy_errors)

        document_type = self.classifier.classify(request.document)
        fields = self.extractor.extract(request.document, document_type)
        validation_reasons = self.validator.validate(document_type, fields)
        if validation_reasons:
            packet = self.review.enqueue(request.document, validation_reasons)
            return self._finish(request, "needs_review", document_type, fields, packet.review_id, validation_reasons)
        return self._finish(request, "completed", document_type, fields, None, ["validated"])

    def _finish(
        self,
        request: ProcessingRequest,
        status: str,
        document_type: str | None,
        fields,
        review_id: str | None,
        reason_codes: list[str],
    ) -> ProcessingResponse:
        """Write audit and save idempotency result in one place."""

        event = self.audit.write(request, status, reason_codes)
        response = ProcessingResponse(
            request_id=request.request_id,
            status=status,
            document_type=document_type,
            fields=list(fields),
            review_id=review_id,
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        return response
