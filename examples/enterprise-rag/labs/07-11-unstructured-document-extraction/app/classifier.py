"""Document type classifier for extraction routing."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import DocumentType, ParsedDocument


class DocumentTypeClassifier:
    """Detect which extraction schema best matches the parsed text."""

    def classify(self, parsed: ParsedDocument) -> DocumentType:
        """Sequence 05: classify document type before field extraction."""

        text = parsed.text.lower()
        if "invoice" in text or "invoice number" in text or "due date" in text:
            return DocumentType("invoice", 0.92, ["invoice_terms"])
        if "agreement" in text or "contract" in text or "effective date" in text:
            return DocumentType("contract", 0.9, ["contract_terms"])
        if "receipt" in text or "paid" in text:
            return DocumentType("receipt", 0.86, ["receipt_terms"])
        return DocumentType("unknown", 0.3, ["unknown_document_type"])
