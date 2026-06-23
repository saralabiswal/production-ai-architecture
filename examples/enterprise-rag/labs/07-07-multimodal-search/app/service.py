"""Main orchestration for the Multi-modal Search lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .index import MultiModalSearchIndex
from .policy import evaluate_query
from .schemas import AuditEvent, SearchAsset, SearchQuery, SearchResponse


class MultiModalSearchService:
    """Search text, image, audio, and video assets through explicit gates."""

    def __init__(
        self,
        index: MultiModalSearchIndex | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.index = index or MultiModalSearchIndex()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, SearchResponse] = {}

    def ingest(self, assets: list[SearchAsset]) -> None:
        """Sequence 02: ingest assets before serving queries."""

        self.index.ingest(assets)

    def search(self, query: SearchQuery) -> SearchResponse:
        """Sequence 03-12: serve one multi-modal search request.

        Purpose: keep the production control path visible: idempotency, request
        policy, modality/metadata narrowing, multi-signal scoring, access
        control, ranking, no-result behavior, and audit.
        """

        # Gate 0: repeated idempotency keys return the same result without
        # rescoring or writing a second audit event.
        replayed = self._idempotency_results.get(query.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        # Gate 1: malformed queries stop before index work.
        reason_codes = evaluate_query(query)
        if reason_codes:
            return self._finish(
                query,
                SearchResponse(status="policy_denied", hits=[], reason_codes=reason_codes),
            )

        # Gate 2-5: the index performs bounded search work and access filtering.
        hits, denied_asset_count = self.index.search(query)
        if not hits:
            codes = ["no_accessible_results"]
            if denied_asset_count:
                codes.append("matching_assets_denied")
            return self._finish(
                query,
                SearchResponse(
                    status="no_results",
                    hits=[],
                    reason_codes=codes,
                    denied_asset_count=denied_asset_count,
                ),
            )

        return self._finish(
            query,
            SearchResponse(
                status="answered",
                hits=hits,
                denied_asset_count=denied_asset_count,
            ),
        )

    def _finish(self, query: SearchQuery, response: SearchResponse) -> SearchResponse:
        """Sequence 11-12: write audit, save idempotency result, return response."""

        self._idempotency_results[query.idempotency_key] = response
        self.audit.write(
            AuditEvent(
                request_id=query.request_id,
                tenant_id=query.user.tenant_id,
                user_id=query.user.user_id,
                status=response.status,
                returned_asset_ids=[hit.asset_id for hit in response.hits],
                reason_codes=list(response.reason_codes),
                denied_asset_count=response.denied_asset_count,
            )
        )
        return response
