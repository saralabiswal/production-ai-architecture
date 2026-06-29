"""Deterministic field extraction."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

from .schemas import ExtractedField, FinancialDocument


class FieldExtractor:
    """Extract key-value fields from financial documents."""

    def extract(self, document: FinancialDocument, document_type: str) -> list[ExtractedField]:
        """Sequence 04: extract fields relevant to the classified document."""

        fields: list[ExtractedField] = []
        patterns = {
            "amount": r"amount:\s*\$?([0-9,.]+)",
            "account": r"account:\s*([A-Z0-9-]+)",
            "vendor": r"vendor:\s*([A-Za-z0-9 &.-]+)",
            "applicant": r"applicant:\s*([A-Za-z0-9 &.-]+)",
        }
        for name, pattern in patterns.items():
            match = re.search(pattern, document.text, flags=re.IGNORECASE)
            if match:
                fields.append(ExtractedField(name, match.group(1).strip(), 0.95))
        if document_type == "unknown":
            return []
        return fields
