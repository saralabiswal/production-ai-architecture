"""Production reference sketch for conflicting-source RAG."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class EvidenceRetriever(Protocol):
    def retrieve(self, question: str, access_context: dict) -> list[dict]:
        """Return accessible evidence chunks with source metadata."""


class ClaimExtractor(Protocol):
    def extract(self, evidence: list[dict]) -> list[dict]:
        """Return normalized claims with spans, confidence, source, and timestamp."""


class ConflictPolicy(Protocol):
    def decide(self, claims: list[dict]) -> dict:
        """Return answered, needs_review, or no_answer with reason codes."""


class ReviewQueue(Protocol):
    def enqueue(self, conflict_packet: dict) -> str:
        """Create a reviewer packet for conflicting claims."""


class RagAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist question, evidence, claims, conflict decision, and outcome."""


# Production path:
# 1. Retrieve accessible evidence with metadata.
# 2. Extract comparable claims from evidence.
# 3. Group claims by subject and normalized value.
# 4. Apply authority, recency, and risk policy.
# 5. Answer only when conflict policy allows it.
# 6. Route conflicting or low-confidence cases to review.
# 7. Emit metrics and audit evidence.
