"""Deterministic context retrieval for grounded quality routes."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

from .schemas import RetrievedContext


def tokenize(text: str) -> set[str]:
    """Convert text into normalized tokens for deterministic overlap scoring."""

    return set(re.findall(r"[a-z0-9]+", text.lower()))


class ContextStore:
    """Small in-memory corpus used by grounded-answer tests and the workbench."""

    def __init__(self) -> None:
        self._chunks = [
            RetrievedContext(
                doc_id="refund_policy",
                chunk_id="refund_policy#1",
                text="Enterprise support refunds are available within 30 days when the account is active.",
                source_uri="kb://refund-policy",
                score=0,
            ),
            RetrievedContext(
                doc_id="password_policy",
                chunk_id="password_policy#1",
                text="Password reset requires identity verification before a new credential is issued.",
                source_uri="kb://password-policy",
                score=0,
            ),
            RetrievedContext(
                doc_id="security_policy",
                chunk_id="security_policy#1",
                text="Confidential support cases require audit logging and restricted model routes.",
                source_uri="kb://security-policy",
                score=0,
            ),
        ]

    def retrieve(self, query: str, top_k: int) -> tuple[list[RetrievedContext], int]:
        """Sequence 17 / Gate 5: retrieve only the context depth allowed by route.

        Returns:
        - retrieved contexts
        - deterministic simulated latency in milliseconds
        """

        if top_k <= 0:
            return [], 0

        query_tokens = tokenize(query)
        scored: list[RetrievedContext] = []
        for chunk in self._chunks:
            score = len(query_tokens & tokenize(chunk.text))
            if score == 0:
                continue
            scored.append(
                RetrievedContext(
                    doc_id=chunk.doc_id,
                    chunk_id=chunk.chunk_id,
                    text=chunk.text,
                    source_uri=chunk.source_uri,
                    score=score,
                )
            )

        scored.sort(key=lambda item: (-item.score, item.doc_id))
        return scored[:top_k], 20 + min(top_k, len(scored)) * 30
