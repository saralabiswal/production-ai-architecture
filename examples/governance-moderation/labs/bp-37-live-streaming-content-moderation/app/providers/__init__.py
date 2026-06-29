"""Optional cloud visual moderation adapters for live streams."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from .aws_rekognition import AwsRekognitionModerationAdapter
from .oci_vision import OciVisionModerationAdapter, OciVisionConfig

__all__ = [
    "AwsRekognitionModerationAdapter",
    "OciVisionModerationAdapter",
    "OciVisionConfig",
]
