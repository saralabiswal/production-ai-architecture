"""Optional OCI Vision moderation adapter for live stream frames.

Official API references:
- `AIServiceVisionClient.analyze_image`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/ai_vision/client/oci.ai_vision.AIServiceVisionClient.html#oci.ai_vision.AIServiceVisionClient.analyze_image
- `AnalyzeImageDetails`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/ai_vision/models/oci.ai_vision.models.AnalyzeImageDetails.html
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import base64
from dataclasses import dataclass

from ..schemas import ModerationSignal


@dataclass(frozen=True)
class OciVisionConfig:
    """Runtime settings for OCI Vision frame analysis."""

    compartment_id: str


class OciVisionModerationAdapter:
    """Analyze one image frame with OCI Vision."""

    def __init__(self, client=None, models=None, config: OciVisionConfig | None = None) -> None:
        self.client = client
        self.models = models
        self.config = config

    def classify_frame(self, image_bytes: bytes) -> list[ModerationSignal]:
        """Call OCI Vision `analyze_image()` and convert labels to signals."""

        if self.config is None:
            raise RuntimeError("OciVisionConfig is required")

        client = self.client or self._create_client()
        details = self._build_details(image_bytes)

        # Actual OCI API call. Production systems would pair these labels with
        # frame offsets and confidence thresholds before taking stream actions.
        response = client.analyze_image(details)
        return [_signal_from_label(label) for label in _labels(getattr(response, "data", response))]

    def _build_details(self, image_bytes: bytes):
        """Build OCI AnalyzeImageDetails for object/classification labels."""

        models = self.models or self._load_models()
        image = models.InlineImageDetails(data=base64.b64encode(image_bytes).decode("ascii"))
        features = [models.ImageObjectDetectionFeature(), models.ImageClassificationFeature()]
        return models.AnalyzeImageDetails(
            compartment_id=self.config.compartment_id,
            image=image,
            features=features,
        )

    def _create_client(self):
        """Create a real OCI Vision client only when needed."""

        try:
            import oci
        except ImportError as exc:
            raise RuntimeError("oci is required to use OciVisionModerationAdapter") from exc
        return oci.ai_vision.AIServiceVisionClient(oci.config.from_file())

    def _load_models(self):
        """Load OCI Vision SDK model classes."""

        try:
            import oci
        except ImportError as exc:
            raise RuntimeError("oci is required to build OCI Vision models") from exc
        return oci.ai_vision.models


def _labels(result) -> list:
    """Return labels from common OCI Vision result shapes."""

    labels = []
    labels.extend(getattr(result, "image_objects", []) or [])
    labels.extend(getattr(result, "labels", []) or [])
    return labels


def _signal_from_label(label) -> ModerationSignal:
    """Map OCI label objects into the lab signal shape."""

    name = (getattr(label, "name", "") or getattr(label, "label", "") or "unknown").lower().replace(" ", "_")
    confidence = float(getattr(label, "confidence", 0) or 0)
    severity = "high" if confidence >= 0.9 or name in {"weapon", "gun", "violence"} else "medium"
    return ModerationSignal(category=name, severity=severity, source="oci_vision")
