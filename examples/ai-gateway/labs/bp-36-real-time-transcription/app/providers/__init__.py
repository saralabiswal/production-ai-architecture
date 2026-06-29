"""Optional speech provider adapters for real-time transcription."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from .aws_transcribe import AwsTranscribeStreamingAdapter, AwsTranscribeStreamConfig
from .oci_speech import OciSpeechTranscriptionJobAdapter, OciSpeechTranscriptionJobConfig

__all__ = [
    "AwsTranscribeStreamingAdapter",
    "AwsTranscribeStreamConfig",
    "OciSpeechTranscriptionJobAdapter",
    "OciSpeechTranscriptionJobConfig",
]
