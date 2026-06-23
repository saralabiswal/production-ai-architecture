"""Optional AWS Transcribe Streaming adapter for real-time transcription.

Official SDK/API reference:
- Amazon Transcribe Streaming SDK uses `start_stream_transcription(...)`.
  https://github.com/awslabs/amazon-transcribe-streaming-sdk

This adapter is small by design. It shows the stream-start request shape; it
does not run the async audio event loop used by the full production SDK.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AwsTranscribeStreamConfig:
    """Runtime settings for AWS Transcribe Streaming."""

    region_name: str = "us-east-1"
    language_code: str = "en-US"
    media_sample_rate_hz: int = 16000
    media_encoding: str = "pcm"
    enable_partial_results_stabilization: bool = True
    partial_results_stability: str = "medium"


class AwsTranscribeStreamingAdapter:
    """Start an Amazon Transcribe Streaming session."""

    def __init__(self, client=None, config: AwsTranscribeStreamConfig | None = None) -> None:
        self.client = client
        self.config = config or AwsTranscribeStreamConfig()

    async def start_stream(self, stream_id: str):
        """Call `start_stream_transcription()` and return the provider stream."""

        client = self.client or self._create_client()

        # Actual AWS Transcribe Streaming API call. Production code writes audio
        # chunks to `stream.input_stream` and reads transcript events from
        # `stream.output_stream`.
        return await client.start_stream_transcription(
            language_code=self.config.language_code,
            media_sample_rate_hz=self.config.media_sample_rate_hz,
            media_encoding=self.config.media_encoding,
            session_id=stream_id,
            enable_partial_results_stabilization=self.config.enable_partial_results_stabilization,
            partial_results_stability=self.config.partial_results_stability,
        )

    def _create_client(self):
        """Create the real async Transcribe Streaming client only when needed."""

        try:
            from amazon_transcribe.client import TranscribeStreamingClient
        except ImportError as exc:
            raise RuntimeError("amazon-transcribe is required to use AwsTranscribeStreamingAdapter") from exc
        return TranscribeStreamingClient(region=self.config.region_name)
