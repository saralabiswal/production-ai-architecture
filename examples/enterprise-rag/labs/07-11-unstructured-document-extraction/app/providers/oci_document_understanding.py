"""Optional OCI Document Understanding parser for the extraction lab.

Official API references used by this teaching adapter:
- `AIServiceDocumentClient.analyze_document`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/ai_document/client/oci.ai_document.AIServiceDocumentClient.html#oci.ai_document.AIServiceDocumentClient.analyze_document
- `AnalyzeDocumentDetails`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/ai_document/models/oci.ai_document.models.AnalyzeDocumentDetails.html

The adapter is intentionally not wired into the default lab path. It exists so
readers can compare the OCI request shape with the deterministic local parser.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import base64
from dataclasses import dataclass

from ..schemas import ParsedDocument


@dataclass(frozen=True)
class OciDocumentUnderstandingConfig:
    """Runtime settings for OCI Document Understanding."""

    compartment_id: str
    language: str = "en"
    document_type: str = "OTHERS"


class OciDocumentUnderstandingParser:
    """Parse document bytes with OCI Document Understanding."""

    def __init__(self, client=None, models=None, config: OciDocumentUnderstandingConfig | None = None) -> None:
        self.client = client
        self.models = models
        self.config = config

    def parse_bytes(self, document_bytes: bytes, doc_id: str) -> ParsedDocument:
        """Call OCI `analyze_document()` and normalize page/line text."""

        if self.config is None:
            raise RuntimeError("OciDocumentUnderstandingConfig is required")

        client = self.client or self._create_client()
        details = self._build_analyze_document_details(document_bytes)

        # Actual OCI API call. The SDK expects an AnalyzeDocumentDetails model
        # with document bytes and requested features.
        response = client.analyze_document(details)
        return ParsedDocument(
            doc_id=doc_id,
            text=_normalize(_text_from_oci_result(getattr(response, "data", response))),
            extraction_mode="oci_document_understanding",
        )

    def _build_analyze_document_details(self, document_bytes: bytes):
        """Build the OCI AnalyzeDocumentDetails model tree."""

        models = self.models or self._load_models()

        # OCI InlineDocumentDetails carries base64 document content. The text
        # extraction feature tells Document Understanding to return page text.
        document = models.InlineDocumentDetails(data=base64.b64encode(document_bytes).decode("ascii"))
        feature = models.DocumentTextExtractionFeature()
        return models.AnalyzeDocumentDetails(
            compartment_id=self.config.compartment_id,
            document=document,
            features=[feature],
            language=self.config.language,
            document_type=self.config.document_type,
        )

    def _create_client(self):
        """Create a real OCI AI Document client only when needed."""

        try:
            import oci
        except ImportError as exc:
            raise RuntimeError("oci is required to use OciDocumentUnderstandingParser") from exc
        return oci.ai_document.AIServiceDocumentClient(oci.config.from_file())

    def _load_models(self):
        """Load OCI SDK models used to build the analyze request."""

        try:
            import oci
        except ImportError as exc:
            raise RuntimeError("oci is required to build OCI document models") from exc
        return oci.ai_document.models


def _text_from_oci_result(result) -> str:
    """Extract page line text from common OCI result shapes."""

    parts: list[str] = []
    for page in getattr(result, "pages", []) or []:
        for line in getattr(page, "lines", []) or []:
            text = getattr(line, "text", "")
            if text:
                parts.append(text)
    return " ".join(parts)


def _normalize(value: str) -> str:
    """Collapse provider text whitespace for deterministic downstream tests."""

    return " ".join(value.split())
