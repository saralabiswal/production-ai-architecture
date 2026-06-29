"""Permission-aware retrieval for the Enterprise Document Q&A lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .chunking import chunk_document, tokenize
from .schemas import DocumentQuestion, EnterpriseDocument, RetrievalHit


class EnterpriseDocumentIndex:
    """Small in-memory retrieval index.

    This is not a vector database. It intentionally uses token overlap so the
    learning focus stays on source controls: metadata filters, Access Control
    List groups, document classification, scoring, freshness, and denied
    evidence accounting.
    """

    def __init__(self) -> None:
        """Create an empty chunk store."""

        self._chunks = []

    def ingest(self, documents: list[EnterpriseDocument]) -> None:
        """Sequence 02: chunk source documents and store retrievable chunks."""

        for document in documents:
            self._chunks.extend(chunk_document(document))

    def search(self, request: DocumentQuestion) -> tuple[list[RetrievalHit], int]:
        """Sequence 07-11: return accessible evidence and denied-match count.

        Return shape:
        - first value: chunks the user is allowed to use as answer evidence
        - second value: matching chunks denied by Access Control List or
          classification checks
        """

        query_tokens = tokenize(request.question)
        user_groups = set(request.user.groups)
        allowed_classifications = set(request.user.allowed_classifications)
        hits: list[RetrievalHit] = []
        denied_chunk_count = 0

        for chunk in self._chunks:
            # Gate 2: token-overlap scoring stands in for embeddings.
            #
            # Example:
            #   query_tokens = {"password", "reset"}
            #   chunk.tokens = {"password", "reset", "approval"}
            #   score = 2
            score = len(query_tokens & chunk.tokens)
            if score == 0:
                continue

            # Gate 3: metadata filters narrow the source set before access
            # control. Example: filters={"department": "finance"} means only
            # finance documents are eligible.
            if not self._matches_filters(chunk.metadata, request.filters):
                continue

            # Gate 4: group permission check. The chunk matched the query, but
            # it cannot be used unless the user belongs to at least one allowed
            # Access Control List group.
            if not user_groups.intersection(chunk.acl_groups):
                denied_chunk_count += 1
                continue

            # Gate 5: classification check. This is separate from group access
            # because some enterprises require both group membership and
            # document classification clearance.
            if chunk.classification not in allowed_classifications:
                denied_chunk_count += 1
                continue

            hits.append(RetrievalHit(chunk=chunk, score=float(score)))

        # Sort strongest evidence first. Freshness breaks ties so newer source
        # material wins when two chunks match the query equally well.
        hits.sort(key=lambda hit: (hit.score, hit.chunk.updated_at), reverse=True)
        return hits[: request.top_k], denied_chunk_count

    def _matches_filters(self, metadata: dict[str, str], filters: dict[str, str]) -> bool:
        """Return whether all requested metadata filters match."""

        return all(metadata.get(key) == value for key, value in filters.items())
