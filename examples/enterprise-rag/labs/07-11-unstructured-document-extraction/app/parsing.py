"""Document parsing boundary for the extraction lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ParsedDocument, SourceDocument


class DocumentParser:
    """Convert a source document into normalized text.

    Purpose: production parsers handle PDFs, scans, images, office files, email
    bodies, layout, tables, and Optical Character Recognition. The lab keeps the
    same boundary but uses plain text fields.
    """

    def parse(self, document: SourceDocument) -> ParsedDocument:
        """Sequence 04: return text from raw text or simulated OCR metadata."""

        if document.raw_text.strip():
            return ParsedDocument(document.doc_id, _normalize(document.raw_text), "text")

        ocr_text = document.metadata.get("ocr_text", "")
        if ocr_text.strip():
            return ParsedDocument(document.doc_id, _normalize(ocr_text), "ocr")

        return ParsedDocument(document.doc_id, "", "empty")


def _normalize(value: str) -> str:
    """Collapse whitespace so downstream extraction is deterministic."""

    return " ".join(value.split())
