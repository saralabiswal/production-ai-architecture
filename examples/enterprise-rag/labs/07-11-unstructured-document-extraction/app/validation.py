"""Schema and confidence validation for extracted fields."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import DocumentType, ExtractedField, ExtractionRequest, ValidationResult

REQUIRED_FIELDS = {
    "invoice": ["vendor", "invoice_number", "invoice_total", "due_date"],
    "contract": ["parties", "effective_date"],
    "receipt": ["merchant", "receipt_total", "purchase_date"],
}


def validate_extraction(
    request: ExtractionRequest,
    document_type: DocumentType,
    fields: list[ExtractedField],
) -> ValidationResult:
    """Sequence 07 / Gate 2: validate schema match, required fields, confidence."""

    reason_codes: list[str] = []

    if document_type.name != request.target_schema:
        reason_codes.append("document_type_mismatch")

    field_map = {field.name: field for field in fields}
    for field_name in REQUIRED_FIELDS[request.target_schema]:
        if field_name not in field_map:
            reason_codes.append(f"missing_{field_name}")

    for field in fields:
        if field.confidence < request.min_confidence:
            reason_codes.append(f"low_confidence_{field.name}")

    return ValidationResult(valid=not reason_codes, reason_codes=reason_codes)
