# Real-time Transcription Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [RealTimeTranscriptionService.start_stream()](app/service.py), [RealTimeTranscriptionService.ingest_chunk()](app/service.py), and [test_real_time_transcription.py](tests/test_real_time_transcription.py).

## Mental Model

Real-time transcription is a stream-control problem around a speech-to-text provider.

```text
Start stream
  -> admission control
  -> active session
  -> ordered chunks
  -> latency policy
  -> partial transcript events
  -> final transcript
  -> audit
```

The transcription model produces text, but the platform controls concurrency, order, latency, retries, and completion.

## Main Gates

1. **Stream idempotency gate**: duplicate stream starts return the original admission result.
2. **Admission gate**: active stream capacity is checked before accepting chunks.
3. **Chunk idempotency gate**: duplicate chunks return the original transcript event.
4. **Latency gate**: chunks over budget mark the stream degraded.
5. **Ordering gate**: out-of-order or duplicate sequences are rejected.
6. **Finalization gate**: final chunks release stream capacity.
7. **Audit gate**: every admission, transcript, and rejection event is recorded.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main stream and chunk control flow |
| `admission.py` | Concurrent stream capacity |
| `buffer.py` | Stream session and ordered chunk state |
| `latency.py` | Real-time latency budget |
| `transcriber.py` | Speech-to-text boundary |
| `audit.py` | Evidence record |
| `schemas.py` | Typed contracts |
| `providers/aws_transcribe.py` | Optional AWS Transcribe Streaming adapter |
| `providers/oci_speech.py` | Optional OCI Speech transcription job adapter |
| `tests/test_speech_providers.py` | Fake-client tests for speech provider request shapes |

## Walkthrough

Read the files in this order:

1. `schemas.py`: understand stream start, audio chunk, and transcript event objects.
2. `admission.py`: see how concurrent stream limits work.
3. `buffer.py`: inspect ordered chunk handling.
4. `latency.py`: see how degraded status is triggered.
5. `transcriber.py`: see the provider boundary.
6. `service.py`: follow stream start and chunk ingestion.
7. `tests/test_real_time_transcription.py`: connect each branch to an executable test.
8. `providers/aws_transcribe.py`: see how a real streaming session starts.
9. `providers/oci_speech.py`: see how an object-storage transcription job is created.

## Cloud Provider Adapter Path

The default `transcriber.py` keeps the lab deterministic. Production code can
replace that boundary with a speech provider while leaving admission, ordering,
latency, and audit logic intact.

1. `AwsTranscribeStreamingAdapter.start_stream()` calls AWS Transcribe Streaming with session ID, language, sample rate, encoding, and partial-result stabilization.
2. Production AWS code would then write audio chunks to the provider input stream and read transcript events from the provider output stream.
3. `OciSpeechTranscriptionJobAdapter.create_job()` builds OCI Speech `CreateTranscriptionJobDetails` for files already staged in Object Storage.
4. `tests/test_speech_providers.py` proves both request shapes with fake clients, so readers can learn the API contract without a cloud account.

## Learning Exercises

1. Add speaker diarization fields.
2. Add per-tenant stream limits.
3. Add partial transcript stabilization.
4. Add provider failover for speech-to-text.
5. Add retention policy for transcripts.
6. Add a runtime provider switch that keeps the service control gates unchanged.
