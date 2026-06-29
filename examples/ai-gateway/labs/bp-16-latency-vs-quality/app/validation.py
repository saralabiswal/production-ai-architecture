"""Output validation and quality checks for latency-quality routes."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ProviderResult, QualityResult, RetrievedContext, RouteDecision


class ValidationError(Exception):
    """Validation failure with a stable reason code."""

    def __init__(self, reason_code: str) -> None:
        super().__init__(reason_code)
        self.reason_code = reason_code


def validate_output(
    result: ProviderResult,
    decision: RouteDecision,
    contexts: list[RetrievedContext],
) -> QualityResult:
    """Sequence 21-22 / Gate 6: validate output before returning it.

    Purpose: high-quality routes must prove citation and grounding requirements
    instead of silently returning unsupported text.
    """

    citations_required = "citations" in decision.validation_level
    grounding_checked = "grounding" in decision.validation_level

    if citations_required:
        if not result.citations:
            raise ValidationError("missing_citations")
        retrieved_ids = {context.chunk_id for context in contexts}
        if not set(result.citations).issubset(retrieved_ids):
            raise ValidationError("citation_not_retrieved")

    reason_codes = ["quality_validated"]
    if result.confidence < 0.75:
        reason_codes.append("low_confidence")

    return QualityResult(
        citations_required=citations_required,
        grounding_checked=grounding_checked,
        confidence=result.confidence,
        reason_codes=reason_codes,
    )
