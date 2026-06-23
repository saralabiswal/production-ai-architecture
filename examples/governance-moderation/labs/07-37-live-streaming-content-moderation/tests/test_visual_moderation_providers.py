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

from app.providers.aws_rekognition import AwsRekognitionModerationAdapter
from app.providers.oci_vision import OciVisionConfig, OciVisionModerationAdapter


class FakeRekognitionClient:
    def __init__(self) -> None:
        self.request = None

    def detect_moderation_labels(self, **kwargs):
        self.request = kwargs
        return {
            "ModerationLabels": [
                {"Name": "Graphic Violence", "ParentName": "Violence", "Confidence": 98.2}
            ]
        }


class FakeOciVisionModels:
    class InlineImageDetails(SimpleNamespace):
        pass

    class ImageObjectDetectionFeature(SimpleNamespace):
        pass

    class ImageClassificationFeature(SimpleNamespace):
        pass

    class AnalyzeImageDetails(SimpleNamespace):
        pass


class FakeOciVisionClient:
    def __init__(self) -> None:
        self.details = None

    def analyze_image(self, details):
        self.details = details
        return SimpleNamespace(data=SimpleNamespace(image_objects=[SimpleNamespace(name="Weapon", confidence=0.95)]))


class VisualModerationProviderTests(unittest.TestCase):
    def test_aws_rekognition_builds_detect_moderation_labels_request(self):
        client = FakeRekognitionClient()
        adapter = AwsRekognitionModerationAdapter(client=client, min_confidence=80.0)

        signals = adapter.classify_frame(b"fake-image")

        self.assertEqual(client.request["Image"], {"Bytes": b"fake-image"})
        self.assertEqual(client.request["MinConfidence"], 80.0)
        self.assertEqual(signals[0].category, "graphic_violence")
        self.assertEqual(signals[0].severity, "high")

    def test_oci_vision_builds_analyze_image_request(self):
        client = FakeOciVisionClient()
        adapter = OciVisionModerationAdapter(
            client=client,
            models=FakeOciVisionModels,
            config=OciVisionConfig(compartment_id="ocid1.compartment.oc1..demo"),
        )

        signals = adapter.classify_frame(b"fake-image")

        self.assertEqual(client.details.compartment_id, "ocid1.compartment.oc1..demo")
        self.assertEqual(len(client.details.features), 2)
        self.assertEqual(signals[0].category, "weapon")
        self.assertEqual(signals[0].severity, "high")


if __name__ == "__main__":
    unittest.main()
