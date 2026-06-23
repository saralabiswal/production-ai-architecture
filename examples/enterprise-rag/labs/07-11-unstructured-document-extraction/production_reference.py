"""Production reference sketch for unstructured document extraction.

This file is intentionally not wired into the lab tests. It shows the
production boundaries that replace the in-memory MVP pieces.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ParsedPage:
    """One parsed page with layout-aware text."""

    page_number: int
    text: str
    tables: list[dict]
    blocks: list[dict]


@dataclass(frozen=True)
class ExtractedValue:
    """One production extracted field with evidence coordinates."""

    name: str
    value: str
    confidence: float
    page_number: int
    bounding_box: dict[str, float]
    evidence_text: str


class DocumentFetcher(Protocol):
    """Production boundary for retrieving source documents."""

    def fetch(self, source_uri: str, requester_context: dict) -> bytes:
        """Return document bytes only after access policy succeeds."""


class DocumentParser(Protocol):
    """Production boundary for text, layout, table, and OCR extraction."""

    def parse(self, document_bytes: bytes, content_type: str) -> list[ParsedPage]:
        """Return parsed pages with text, layout blocks, and tables."""


class DocumentClassifier(Protocol):
    """Production boundary for document type detection."""

    def classify(self, pages: list[ParsedPage]) -> dict:
        """Return document type, confidence, and reason codes."""


class SchemaExtractor(Protocol):
    """Production boundary for schema-specific extraction."""

    def extract(self, pages: list[ParsedPage], schema: dict) -> list[ExtractedValue]:
        """Return extracted fields with confidence and evidence."""


class ExtractionValidator(Protocol):
    """Production boundary for schema and business-rule validation."""

    def validate(self, values: list[ExtractedValue], schema: dict) -> dict:
        """Return valid flag, errors, warnings, and confidence details."""


class ReviewQueue(Protocol):
    """Production boundary for human review of uncertain extraction."""

    def submit(self, packet: dict) -> str:
        """Create a review task with compact evidence."""


class ExtractionAuditSink(Protocol):
    """Production boundary for extraction audit evidence."""

    def write(self, event: dict) -> None:
        """Persist source, schema, model, validation, review, and trace evidence."""


# Example production control path:
#
# 1. Validate schema, tenant, classification, and source permissions.
# 2. Fetch document bytes and compute checksum.
# 3. Parse text, layout, tables, and Optical Character Recognition results.
# 4. Classify document type and compare it with requested schema.
# 5. Extract fields using schema-specific extractor or model.
# 6. Validate required fields, data types, totals, and confidence thresholds.
# 7. Route incomplete or low-confidence results to human review.
# 8. Persist structured record only when validation policy allows it.
# 9. Write audit with schema version, parser version, model version, reason codes, and trace ID.
