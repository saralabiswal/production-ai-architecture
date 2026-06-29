"""Permission-aware evidence retrieval."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .corpus import SourceCorpus
from .schemas import EvidenceChunk, RagRequest
from .text import extract_claim, tokenize


class EvidenceRetriever:
    """Retrieve source evidence the user is allowed to see."""

    def __init__(self, corpus: SourceCorpus) -> None:
        self.corpus = corpus

    def retrieve(self, request: RagRequest) -> list[EvidenceChunk]:
        """Sequence 03: retrieve accessible documents by token overlap."""

        query_terms = tokenize(request.question)
        chunks: list[EvidenceChunk] = []
        for document in self.corpus.documents:
            if not (request.user_groups & document.access_groups):
                continue
            score = len(query_terms & tokenize(document.text + " " + document.title))
            if score == 0:
                continue
            chunks.append(EvidenceChunk(document=document, score=score, claim=extract_claim(document.text)))
        return sorted(chunks, key=lambda chunk: (-chunk.score, -chunk.document.updated_day, chunk.document.document_id))
