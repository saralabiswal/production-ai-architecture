"""Optional AWS Textract parser for the unstructured extraction lab.

Official API references used by this teaching adapter:
- Boto3 Textract `analyze_document`:
  https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/textract/client/analyze_document.html

The lab does not require AWS credentials. Tests inject a fake client and verify
the request shape that a production adapter would send to Textract.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass

from ..schemas import ParsedDocument


@dataclass(frozen=True)
class TextractDocumentConfig:
    """Runtime settings for the AWS Textract adapter."""

    region_name: str = "us-east-1"
    feature_types: tuple[str, ...] = ("FORMS", "TABLES")


class AwsTextractDocumentParser:
    """Parse document bytes with Amazon Textract and normalize line text."""

    def __init__(self, client=None, config: TextractDocumentConfig | None = None) -> None:
        self.client = client
        self.config = config or TextractDocumentConfig()

    def parse_bytes(self, document_bytes: bytes, doc_id: str) -> ParsedDocument:
        """Call Textract `analyze_document()` and return a `ParsedDocument`.

        Teaching sequence:
        1. Build the provider request from the lab-neutral input.
        2. Call the actual Textract API boundary.
        3. Convert provider-specific `Blocks` into the lab's normalized text.
        """

        client = self.client or self._create_client()
        request = self._build_request(document_bytes)

        # Actual AWS API call. `Document={"Bytes": ...}` is the synchronous
        # small-document path. Production systems commonly use S3 plus
        # asynchronous StartDocumentAnalysis for larger files.
        response = client.analyze_document(**request)
        return ParsedDocument(doc_id=doc_id, text=_normalize(_lines_from_blocks(response)), extraction_mode="aws_textract")

    def _build_request(self, document_bytes: bytes) -> dict:
        """Build the Textract request body."""

        return {
            "Document": {"Bytes": document_bytes},
            "FeatureTypes": list(self.config.feature_types),
        }

    def _create_client(self):
        """Create a real Boto3 Textract client only when needed."""

        try:
            import boto3
        except ImportError as exc:
            raise RuntimeError("boto3 is required to use AwsTextractDocumentParser") from exc
        return boto3.client("textract", region_name=self.config.region_name)


def _lines_from_blocks(response: dict) -> str:
    """Extract Textract LINE block text in provider response order."""

    return " ".join(
        block.get("Text", "")
        for block in response.get("Blocks", [])
        if block.get("BlockType") == "LINE" and block.get("Text")
    )


def _normalize(value: str) -> str:
    """Collapse provider text whitespace for deterministic downstream tests."""

    return " ".join(value.split())
