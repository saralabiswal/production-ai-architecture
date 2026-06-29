"""Financial document type classifier."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import FinancialDocument


class DocumentClassifier:
    """Classify supported financial document types."""

    def classify(self, document: FinancialDocument) -> str:
        """Sequence 03: classify by explicit document markers."""

        text = document.text.lower()
        if "invoice" in text:
            return "invoice"
        if "bank statement" in text:
            return "bank_statement"
        if "loan application" in text:
            return "loan_application"
        return "unknown"
