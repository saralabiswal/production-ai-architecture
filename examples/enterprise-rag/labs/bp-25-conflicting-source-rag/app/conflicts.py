"""Conflict detection for retrieved claims."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ConflictReport, EvidenceChunk


class ConflictDetector:
    """Group evidence by claim and detect disagreement."""

    def analyze(self, chunks: list[EvidenceChunk]) -> ConflictReport:
        """Sequence 04: report conflict instead of forcing one answer."""

        claims: dict[str, list[str]] = {}
        for chunk in chunks:
            claims.setdefault(chunk.claim, []).append(chunk.document.document_id)
        if len(claims) > 1:
            return ConflictReport(True, claims, ["conflicting_claims_detected"])
        if not claims:
            return ConflictReport(False, claims, ["no_evidence"])
        return ConflictReport(False, claims, ["claims_agree"])
