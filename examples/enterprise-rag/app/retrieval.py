"""Permission-aware in-memory retrieval for Enterprise Retrieval-Augmented Generation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .chunking import chunk_document, tokenize
from .schemas import Chunk, Document, QueryRequest, RetrievalHit


class InMemoryRagIndex:
    """Small permission-aware retrieval index.

    This is not a vector database. It intentionally uses token overlap so the
    control behavior is visible: ingest, filter by Access Control List groups
    and metadata, score, and sort by score plus freshness.
    """

    def __init__(self) -> None:
        """Create the local chunk store."""

        self._chunks: list[Chunk] = []

    def ingest(self, documents: list[Document]) -> None:
        """Sequence 02: chunk documents and add them to the index."""

        for document in documents:
            self._chunks.extend(chunk_document(document))

    def search(self, request: QueryRequest) -> tuple[list[RetrievalHit], int]:
        """Sequence 06-08: retrieve permitted chunks for a query.

        Purpose: apply token scoring, metadata filters, Access Control List
        filters, and freshness sorting in one visible control path.

        Return shape:
        - first value: chunks the caller is allowed to use as answer evidence
        - second value: matching chunks that were denied by permissions
        """

        # Convert the user's query into the same token format stored on each
        # chunk. Example:
        #   request.query = "password reset"
        #   query_tokens = {"password", "reset"}
        query_tokens = tokenize(request.query)

        # Convert the user's enterprise groups into a set so permission checks
        # are fast and easy to read.
        # Example:
        #   request.groups = ["support"]
        #   accessible_groups = {"support"}
        accessible_groups = set(request.groups)

        # `hits` collects chunks that match the query and pass permissions.
        hits: list[RetrievalHit] = []

        # `denied_chunk_count` is useful evidence. It tells the caller that
        # relevant chunks existed, but the user was not allowed to retrieve them.
        denied_chunk_count = 0

        for chunk in self._chunks:
            # Check whether this chunk shares words with the query.
            #
            # The `&` operator means set intersection: keep only values that
            # appear in both sets.
            #
            # Example:
            #   query_tokens = {"password", "reset"}
            #   chunk.tokens = {"password", "reset", "identity", "verification"}
            #   query_tokens & chunk.tokens = {"password", "reset"}
            #   score = 2
            #
            # In production, a vector database or hybrid search system would
            # usually replace this simple overlap score. The example uses token
            # overlap so the retrieval behavior is deterministic and easy to
            # test.
            score = len(query_tokens & chunk.tokens)

            # If no query words appear in this chunk, it cannot help answer the
            # query, so skip it and inspect the next chunk.
            if score == 0:
                continue

            # Metadata filters narrow the source set before Access Control List
            # checks. Example:
            #   request.filters = {"department": "finance"}
            #   chunk.metadata must contain {"department": "finance"}
            if not self._matches_filters(chunk, request.filters):
                continue

            # Access Control List filtering is the enterprise boundary: matching
            # chunks are counted as denied rather than silently invisible to the
            # learner.
            #
            # Example:
            #   accessible_groups = {"support"}
            #   chunk.acl_groups = ["legal"]
            #   accessible_groups.intersection(chunk.acl_groups) = set()
            #
            # That means the chunk matched the query, but the user cannot use it.
            if not accessible_groups.intersection(chunk.acl_groups):
                denied_chunk_count += 1
                continue

            # The chunk matched the query, passed metadata filters, and passed
            # Access Control List checks. Add it as retrievable evidence.
            hits.append(RetrievalHit(chunk=chunk, score=float(score)))

        # Sort best evidence first.
        #
        # Primary sort: score, so chunks sharing more query words rank higher.
        # Tie-breaker: updated_at, so newer source material wins when scores are
        # equal.
        hits.sort(key=lambda hit: (hit.score, hit.chunk.updated_at), reverse=True)

        # Return only the requested number of hits. `top_k=3` means at most three
        # chunks are returned as answer evidence.
        return hits[: request.top_k], denied_chunk_count

    def _matches_filters(self, chunk: Chunk, filters: dict[str, str]) -> bool:
        """Sequence 07: return whether a chunk satisfies query metadata filters.

        Example:
        - filters = {"department": "finance"}
        - chunk.metadata = {"department": "finance", "region": "us"}
        - result = True
        """

        # `all(...)` means every requested filter must match. If filters is empty,
        # `all(...)` returns True, so the chunk is not filtered out by metadata.
        return all(chunk.metadata.get(key) == value for key, value in filters.items())
