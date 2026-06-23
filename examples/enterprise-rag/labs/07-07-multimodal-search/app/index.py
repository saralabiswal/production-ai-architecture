"""Search index for the Multi-modal Search lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .policy import metadata_matches, user_can_access
from .schemas import SearchAsset, SearchHit, SearchQuery
from .scoring import hit_from_asset, score_asset, tokenize


class MultiModalSearchIndex:
    """In-memory index that simulates a production multi-modal retrieval layer."""

    def __init__(self) -> None:
        self._assets: list[SearchAsset] = []

    def ingest(self, assets: list[SearchAsset]) -> None:
        """Sequence 02: load searchable assets into the lab index.

        Purpose: production ingestion would extract text, captions, image labels,
        transcripts, embeddings, metadata, permissions, and freshness signals.
        The lab receives those extracted fields directly so retrieval behavior is
        easy to inspect.
        """

        self._assets.extend(assets)

    def search(self, query: SearchQuery) -> tuple[list[SearchHit], int]:
        """Sequence 05-10: score, filter, rank, and return accessible hits.

        The order matters:
        1. modality and metadata narrow the candidate set
        2. scoring decides whether the asset matches the query
        3. access control removes matches the user cannot see
        4. ranking sorts only access-approved hits

        `denied_asset_count` counts matching assets hidden by access policy. It
        is useful operational evidence, but the denied content itself is never
        exposed to the caller.
        """

        query_tokens = tokenize(query.query)
        hits: list[SearchHit] = []
        denied_asset_count = 0

        for asset in self._assets:
            if asset.modality not in query.modalities:
                continue
            if not metadata_matches(asset, query.filters):
                continue

            evidence = score_asset(asset, query_tokens)
            if evidence.score < query.min_score:
                continue

            if not user_can_access(asset, query.user):
                denied_asset_count += 1
                continue

            hits.append(hit_from_asset(asset, evidence))

        hits.sort(key=lambda hit: (-hit.score, -hit.updated_at, hit.title))
        return hits[: query.top_k], denied_asset_count
