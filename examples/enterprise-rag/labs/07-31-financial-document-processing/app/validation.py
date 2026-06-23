"""Financial extraction validation and risk flags."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ExtractedField


REQUIRED_FIELDS = {
    "invoice": {"amount", "vendor"},
    "bank_statement": {"amount", "account"},
    "loan_application": {"amount", "applicant"},
}


class FinancialValidator:
    """Validate required fields and suspicious values."""

    def validate(self, document_type: str, fields: list[ExtractedField]) -> list[str]:
        """Sequence 05: return validation and risk reason codes."""

        if document_type == "unknown":
            return ["unknown_document_type"]
        names = {field.name for field in fields}
        missing = sorted(REQUIRED_FIELDS[document_type] - names)
        reasons = [f"missing:{name}" for name in missing]
        amount = next((field.value for field in fields if field.name == "amount"), None)
        if amount:
            numeric = float(amount.replace(",", ""))
            if numeric >= 100_000:
                reasons.append("large_amount_review")
        if any(field.confidence < 0.9 for field in fields):
            reasons.append("low_confidence")
        return reasons
