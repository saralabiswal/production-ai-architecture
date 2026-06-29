"""Main orchestration for the Legal Document Review lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .clauses import ClauseExtractor
from .playbook import LegalPlaybook
from .policy import evaluate_request
from .review import CounselReviewQueue
from .risk import LegalRiskAnalyzer
from .schemas import LegalReviewRequest, LegalReviewResult


class LegalDocumentReviewService:
    """Support legal document review through governed extraction and review gates."""

    def __init__(
        self,
        extractor: ClauseExtractor | None = None,
        playbook: LegalPlaybook | None = None,
        analyzer: LegalRiskAnalyzer | None = None,
        review_queue: CounselReviewQueue | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.extractor = extractor or ClauseExtractor()
        self.playbook = playbook or LegalPlaybook()
        self.analyzer = analyzer or LegalRiskAnalyzer()
        self.review_queue = review_queue or CounselReviewQueue()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, LegalReviewResult] = {}

    def review(self, request: LegalReviewRequest) -> LegalReviewResult:
        """Sequence 02-13: run one legal document review support workflow."""

        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        policy_errors = evaluate_request(request)
        if policy_errors:
            return self._finish(request, "policy_denied", [], [], [], policy_errors, None)

        clauses = self.extractor.extract(request.document)
        if not clauses:
            return self._finish(request, "needs_review", [], [], [], ["no_clauses_extracted"], None)

        rules = self.playbook.rules_for([clause.clause_type for clause in clauses])
        findings = self.analyzer.analyze(clauses, rules)
        citations = [rule.rule_id for rule in rules]

        reason_codes = ["counsel_review_required"]
        if findings:
            reason_codes.append("risk_findings_present")

        review_packet_id = self.review_queue.add(
            request.document.doc_id,
            findings,
            [clause.clause_type for clause in clauses],
        )
        return self._finish(request, "needs_counsel_review", clauses, findings, citations, reason_codes, review_packet_id)

    def _finish(self, request, status, clauses, findings, citations, reason_codes, review_packet_id):
        event = self.audit.write(request, status, findings, reason_codes)
        result = LegalReviewResult(
            request_id=request.request_id,
            status=status,
            clauses=clauses,
            findings=findings,
            citations=citations,
            reason_codes=list(reason_codes),
            review_packet_id=review_packet_id,
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = result
        return result
