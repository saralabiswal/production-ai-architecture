"""Production reference sketch for financial document processing."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class DocumentAccessService(Protocol):
    def allowed(self, user_context: dict, document_metadata: dict) -> bool:
        """Return True when the requester may process the document."""


class DocumentParser(Protocol):
    def parse(self, document_bytes: bytes) -> dict:
        """Return text, layout, pages, tables, fields, and confidence."""


class FinancialValidator(Protocol):
    def validate(self, document_type: str, fields: dict, context: dict) -> dict:
        """Return validation findings and risk flags."""


class ReviewWorkflow(Protocol):
    def create_packet(self, document: dict, findings: list[dict]) -> str:
        """Create a human-review packet."""


class FinancialAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist access, parser, extraction, validation, review, and trace evidence."""


# Production path:
# 1. Verify tenant, account, role, and classification access.
# 2. Parse document with OCR/layout extraction.
# 3. Classify document and extract schema-specific fields.
# 4. Validate required fields, totals, duplicates, sanctions, and confidence.
# 5. Route risky or invalid documents to review.
# 6. Store structured output and audit evidence.
