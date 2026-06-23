"""Deterministic field extraction for known schemas."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

from .schemas import ExtractedField, ParsedDocument


class SchemaFieldExtractor:
    """Extract structured fields from normalized document text."""

    def extract(self, parsed: ParsedDocument, target_schema: str) -> list[ExtractedField]:
        """Sequence 06: extract fields for the requested schema.

        Purpose: production systems may use layout-aware models, LLM extraction,
        or document AI services here. The lab uses deterministic patterns so
        tests are stable and the schema boundary is easy to read.
        """

        if target_schema == "invoice":
            return self._invoice(parsed.text)
        if target_schema == "contract":
            return self._contract(parsed.text)
        if target_schema == "receipt":
            return self._receipt(parsed.text)
        return []

    def _invoice(self, text: str) -> list[ExtractedField]:
        fields: list[ExtractedField] = []
        fields.extend(_field("vendor", r"Vendor:\s*([^.;]+)", text, 0.95))
        fields.extend(_field("invoice_number", r"Invoice(?: Number| #)?:\s*([A-Z0-9-]+)", text, 0.95))

        total_confidence = 0.62 if "approximately" in text.lower() else 0.96
        fields.extend(_field("invoice_total", r"Total:\s*\$?([0-9,.]+)", text, total_confidence))
        fields.extend(_field("due_date", r"Due Date:\s*([0-9-]+)", text, 0.93))
        return fields

    def _contract(self, text: str) -> list[ExtractedField]:
        fields: list[ExtractedField] = []
        fields.extend(_field("parties", r"Parties:\s*([^.;]+)", text, 0.9))
        fields.extend(_field("effective_date", r"Effective Date:\s*([0-9-]+)", text, 0.92))
        fields.extend(_field("termination_days", r"Termination Notice:\s*([0-9]+)\s*days", text, 0.88))
        return fields

    def _receipt(self, text: str) -> list[ExtractedField]:
        fields: list[ExtractedField] = []
        fields.extend(_field("merchant", r"Merchant:\s*([^.;]+)", text, 0.94))
        fields.extend(_field("receipt_total", r"Total:\s*\$?([0-9,.]+)", text, 0.94))
        fields.extend(_field("purchase_date", r"Date:\s*([0-9-]+)", text, 0.9))
        return fields


def _field(name: str, pattern: str, text: str, confidence: float) -> list[ExtractedField]:
    match = re.search(pattern, text, flags=re.IGNORECASE)
    if not match:
        return []
    value = match.group(1).strip().rstrip(".")
    evidence = match.group(0).strip()
    return [ExtractedField(name, value, confidence, evidence)]
