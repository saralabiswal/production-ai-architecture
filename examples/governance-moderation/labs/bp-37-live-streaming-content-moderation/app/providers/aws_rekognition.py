"""Optional AWS Rekognition moderation adapter for live stream frames.

Official API reference:
- Boto3 Rekognition `detect_moderation_labels`:
  https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/rekognition/client/detect_moderation_labels.html
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from ..schemas import ModerationSignal


class AwsRekognitionModerationAdapter:
    """Detect moderation labels in one image frame."""

    def __init__(self, client=None, region_name: str = "us-east-1", min_confidence: float = 70.0) -> None:
        self.client = client
        self.region_name = region_name
        self.min_confidence = min_confidence

    def classify_frame(self, image_bytes: bytes) -> list[ModerationSignal]:
        """Call Rekognition and convert labels into lab moderation signals."""

        client = self.client or self._create_client()

        # Actual AWS API call. A production live-stream system samples frames or
        # consumes a video analysis pipeline; this adapter shows one image call.
        response = client.detect_moderation_labels(
            Image={"Bytes": image_bytes},
            MinConfidence=self.min_confidence,
        )
        return [_signal_from_label(label) for label in response.get("ModerationLabels", [])]

    def _create_client(self):
        """Create a real Boto3 Rekognition client only when needed."""

        try:
            import boto3
        except ImportError as exc:
            raise RuntimeError("boto3 is required to use AwsRekognitionModerationAdapter") from exc
        return boto3.client("rekognition", region_name=self.region_name)


def _signal_from_label(label: dict) -> ModerationSignal:
    """Map Rekognition label taxonomy into the lab signal shape."""

    name = label.get("Name", "unknown").lower().replace(" ", "_")
    parent = label.get("ParentName", "").lower()
    confidence = float(label.get("Confidence", 0))
    severity = "high" if confidence >= 90 or parent in {"violence", "weapons"} else "medium"
    return ModerationSignal(category=name, severity=severity, source="aws_rekognition")
