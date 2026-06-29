# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import asyncio
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.providers.aws_transcribe import AwsTranscribeStreamingAdapter
from app.providers.oci_speech import OciSpeechTranscriptionJobAdapter, OciSpeechTranscriptionJobConfig


class FakeTranscribeClient:
    def __init__(self) -> None:
        self.kwargs = None

    async def start_stream_transcription(self, **kwargs):
        self.kwargs = kwargs
        return SimpleNamespace(input_stream="input", output_stream="output")


class FakeOciSpeechModels:
    class ObjectLocation(SimpleNamespace):
        pass

    class ObjectListInlineInputLocation(SimpleNamespace):
        pass

    class OutputLocation(SimpleNamespace):
        pass

    class CreateTranscriptionJobDetails(SimpleNamespace):
        pass


class FakeOciSpeechClient:
    def __init__(self) -> None:
        self.details = None
        self.retry_token = None

    def create_transcription_job(self, details, opc_retry_token=None):
        self.details = details
        self.retry_token = opc_retry_token
        return SimpleNamespace(data=SimpleNamespace(id="job_1"))


class SpeechProviderTests(unittest.TestCase):
    def test_aws_transcribe_streaming_start_shape(self):
        async def run_test():
            client = FakeTranscribeClient()
            adapter = AwsTranscribeStreamingAdapter(client=client)

            stream = await adapter.start_stream("stream_1")

            self.assertEqual(client.kwargs["language_code"], "en-US")
            self.assertEqual(client.kwargs["media_sample_rate_hz"], 16000)
            self.assertEqual(client.kwargs["media_encoding"], "pcm")
            self.assertEqual(client.kwargs["session_id"], "stream_1")
            self.assertEqual(stream.output_stream, "output")

        asyncio.run(run_test())

    def test_oci_speech_transcription_job_shape(self):
        client = FakeOciSpeechClient()
        adapter = OciSpeechTranscriptionJobAdapter(
            client=client,
            models=FakeOciSpeechModels,
            config=OciSpeechTranscriptionJobConfig(
                compartment_id="ocid1.compartment.oc1..demo",
                input_namespace="input-ns",
                input_bucket="audio-in",
                output_namespace="output-ns",
                output_bucket="transcripts",
            ),
        )

        response = adapter.create_job("stream_1", ["audio/stream_1.wav"])

        self.assertEqual(response.data.id, "job_1")
        self.assertEqual(client.retry_token, "stream_1")
        self.assertEqual(client.details.compartment_id, "ocid1.compartment.oc1..demo")
        self.assertEqual(client.details.input_location.object_locations[0].object_names, ["audio/stream_1.wav"])
        self.assertEqual(client.details.output_location.bucket_name, "transcripts")


if __name__ == "__main__":
    unittest.main()
