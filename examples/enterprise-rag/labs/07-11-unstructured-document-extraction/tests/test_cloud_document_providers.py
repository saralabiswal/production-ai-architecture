# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.providers.aws_textract import AwsTextractDocumentParser
from app.providers.oci_document_understanding import (
    OciDocumentUnderstandingConfig,
    OciDocumentUnderstandingParser,
)


class FakeTextractClient:
    def __init__(self) -> None:
        self.request = None

    def analyze_document(self, **kwargs):
        self.request = kwargs
        return {
            "Blocks": [
                {"BlockType": "LINE", "Text": "Invoice Number INV-100"},
                {"BlockType": "WORD", "Text": "ignored"},
                {"BlockType": "LINE", "Text": "Total 42.00"},
            ]
        }


class FakeOciModels:
    class InlineDocumentDetails(SimpleNamespace):
        pass

    class DocumentTextExtractionFeature(SimpleNamespace):
        pass

    class AnalyzeDocumentDetails(SimpleNamespace):
        pass


class FakeOciDocumentClient:
    def __init__(self) -> None:
        self.details = None

    def analyze_document(self, details):
        self.details = details
        return SimpleNamespace(
            data=SimpleNamespace(
                pages=[
                    SimpleNamespace(
                        lines=[
                            SimpleNamespace(text="Contract ACME"),
                            SimpleNamespace(text="Effective Date 2026-01-01"),
                        ]
                    )
                ]
            )
        )


class CloudDocumentProviderTests(unittest.TestCase):
    def test_aws_textract_maps_bytes_to_analyze_document_request(self):
        fake_client = FakeTextractClient()
        parser = AwsTextractDocumentParser(client=fake_client)

        parsed = parser.parse_bytes(b"fake-pdf", "doc_1")

        self.assertEqual(fake_client.request["Document"], {"Bytes": b"fake-pdf"})
        self.assertEqual(fake_client.request["FeatureTypes"], ["FORMS", "TABLES"])
        self.assertEqual(parsed.extraction_mode, "aws_textract")
        self.assertEqual(parsed.text, "Invoice Number INV-100 Total 42.00")

    def test_oci_document_understanding_builds_analyze_details(self):
        fake_client = FakeOciDocumentClient()
        parser = OciDocumentUnderstandingParser(
            client=fake_client,
            models=FakeOciModels,
            config=OciDocumentUnderstandingConfig(compartment_id="ocid1.compartment.oc1..demo"),
        )

        parsed = parser.parse_bytes(b"fake-pdf", "doc_2")

        self.assertEqual(fake_client.details.compartment_id, "ocid1.compartment.oc1..demo")
        self.assertEqual(fake_client.details.language, "en")
        self.assertEqual(fake_client.details.document_type, "OTHERS")
        self.assertEqual(len(fake_client.details.features), 1)
        self.assertEqual(parsed.extraction_mode, "oci_document_understanding")
        self.assertEqual(parsed.text, "Contract ACME Effective Date 2026-01-01")


if __name__ == "__main__":
    unittest.main()
