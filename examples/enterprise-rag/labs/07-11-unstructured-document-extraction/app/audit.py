"""Audit sink for the Unstructured Document Extraction lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AuditEvent, ExtractedField, ExtractionRequest


class AuditLog:
    """Collect terminal extraction events for tests and learning."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def write(
        self,
        request: ExtractionRequest,
        status: str,
        fields: list[ExtractedField],
        reason_codes: list[str],
    ) -> AuditEvent:
        """Sequence 13: persist terminal extraction evidence."""

        event = AuditEvent(
            event_id=f"audit_{len(self.events) + 1}",
            request_id=request.request_id,
            doc_id=request.document.doc_id,
            status=status,
            target_schema=request.target_schema,
            field_names=[field.name for field in fields],
            reason_codes=list(reason_codes),
        )
        self.events.append(event)
        return event
