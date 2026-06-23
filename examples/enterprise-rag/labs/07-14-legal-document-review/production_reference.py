"""Production reference sketch for legal document review."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class MatterAccessService(Protocol):
    def allowed(self, user_context: dict, document_metadata: dict) -> bool:
        """Return True only when the requester can access the matter/document."""


class ClauseExtractor(Protocol):
    def extract(self, document: bytes, schema: dict) -> list[dict]:
        """Return clauses with type, text, confidence, page, and offsets."""


class LegalPlaybookService(Protocol):
    def rules(self, jurisdiction: str, contract_type: str) -> list[dict]:
        """Return approved rules for counsel-reviewed comparison."""


class CounselReviewSystem(Protocol):
    def create_packet(self, evidence: dict) -> str:
        """Create counsel review packet."""


class LegalAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist access, clause, playbook, finding, review, and trace evidence."""


# Production path:
# 1. Verify matter and document access.
# 2. Extract clauses with evidence coordinates.
# 3. Retrieve jurisdiction-specific playbook rules.
# 4. Analyze risk and missing clauses.
# 5. Create counsel review packet.
# 6. Audit every terminal outcome.
