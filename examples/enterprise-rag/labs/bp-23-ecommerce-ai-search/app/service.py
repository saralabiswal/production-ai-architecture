"""Main orchestration for e-commerce AI search."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .answer import SearchAnswerComposer
from .audit import AuditLog
from .catalog import ProductCatalog
from .policy import evaluate_request
from .ranking import ProductRanker
from .retrieval import ProductRetriever
from .schemas import SearchRequest, SearchResponse


class EcommerceSearchService:
    """Run policy, retrieval, ranking, answer composition, and audit."""

    def __init__(
        self,
        catalog: ProductCatalog | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.catalog = catalog or ProductCatalog()
        self.retriever = ProductRetriever(self.catalog)
        self.ranker = ProductRanker()
        self.composer = SearchAnswerComposer()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, SearchResponse] = {}

    def search(self, request: SearchRequest) -> SearchResponse:
        """Sequence 01-07: execute a grounded product search."""

        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        policy_errors = evaluate_request(request)
        if policy_errors:
            return self._finish(request, "policy_denied", "", [], policy_errors)

        candidates = self.retriever.retrieve(request)
        ranked = self.ranker.rank(request, candidates)
        product_ids = [hit.product.product_id for hit in ranked[:3]]
        reason_codes = [reason for hit in ranked[:3] for reason in hit.reason_codes]
        answer = self.composer.compose(request, ranked)
        status = "completed" if ranked else "no_results"
        if not ranked:
            reason_codes = ["no_in_stock_matches"]
        return self._finish(request, status, answer, product_ids, reason_codes)

    def _finish(
        self,
        request: SearchRequest,
        status: str,
        answer: str,
        product_ids: list[str],
        reason_codes: list[str],
    ) -> SearchResponse:
        """Write audit and save idempotency result in one place."""

        event = self.audit.write(request, status, product_ids, reason_codes)
        response = SearchResponse(
            request_id=request.request_id,
            status=status,
            answer=answer,
            product_ids=list(product_ids),
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        return response
