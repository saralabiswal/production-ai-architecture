"""Answer composer that respects conflicts."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ConflictReport, EvidenceChunk, RagRequest


class ConflictAwareAnswerComposer:
    """Compose answer, no-answer, or needs-review text from evidence."""

    def compose(self, request: RagRequest, chunks: list[EvidenceChunk], report: ConflictReport) -> str:
        """Sequence 05: avoid pretending conflicting evidence is settled."""

        if not chunks:
            return f"I do not have enough accessible evidence to answer: {request.question}"
        if report.has_conflict:
            options = "; ".join(f"{claim} ({', '.join(doc_ids)})" for claim, doc_ids in report.claims.items())
            return f"Sources conflict. Review required. Claims found: {options}"
        return next(iter(report.claims.keys()))
