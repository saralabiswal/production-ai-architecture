"""Optional OCI Speech adapter for transcription jobs.

Official API references:
- `AIServiceSpeechClient.create_transcription_job`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/ai_speech/client/oci.ai_speech.AIServiceSpeechClient.html#oci.ai_speech.AIServiceSpeechClient.create_transcription_job
- `CreateTranscriptionJobDetails`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/ai_speech/models/oci.ai_speech.models.CreateTranscriptionJobDetails.html

OCI Speech also exposes real-time session token and realtime message models.
This adapter shows the common object-storage transcription job path because it
is simpler to test without a live WebSocket/audio stream.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class OciSpeechTranscriptionJobConfig:
    """Runtime settings for an OCI Speech transcription job."""

    compartment_id: str
    input_namespace: str
    input_bucket: str
    output_namespace: str
    output_bucket: str


class OciSpeechTranscriptionJobAdapter:
    """Create an OCI Speech transcription job from object storage inputs."""

    def __init__(self, client=None, models=None, config: OciSpeechTranscriptionJobConfig | None = None) -> None:
        self.client = client
        self.models = models
        self.config = config

    def create_job(self, display_name: str, object_names: list[str]):
        """Call OCI `create_transcription_job()` and return the job object."""

        if self.config is None:
            raise RuntimeError("OciSpeechTranscriptionJobConfig is required")

        client = self.client or self._create_client()
        details = self._build_details(display_name, object_names)

        # Actual OCI API call. `opc_retry_token` should be stable for idempotent
        # production job creation.
        return client.create_transcription_job(details, opc_retry_token=display_name)

    def _build_details(self, display_name: str, object_names: list[str]):
        """Build CreateTranscriptionJobDetails and object-storage locations."""

        models = self.models or self._load_models()
        input_location = models.ObjectListInlineInputLocation(
            object_locations=[
                models.ObjectLocation(
                    namespace_name=self.config.input_namespace,
                    bucket_name=self.config.input_bucket,
                    object_names=object_names,
                )
            ]
        )
        output_location = models.OutputLocation(
            namespace_name=self.config.output_namespace,
            bucket_name=self.config.output_bucket,
        )
        return models.CreateTranscriptionJobDetails(
            display_name=display_name,
            compartment_id=self.config.compartment_id,
            input_location=input_location,
            output_location=output_location,
        )

    def _create_client(self):
        """Create a real OCI Speech client only when needed."""

        try:
            import oci
        except ImportError as exc:
            raise RuntimeError("oci is required to use OciSpeechTranscriptionJobAdapter") from exc
        return oci.ai_speech.AIServiceSpeechClient(oci.config.from_file())

    def _load_models(self):
        """Load OCI Speech SDK model classes."""

        try:
            import oci
        except ImportError as exc:
            raise RuntimeError("oci is required to build OCI Speech models") from exc
        return oci.ai_speech.models
