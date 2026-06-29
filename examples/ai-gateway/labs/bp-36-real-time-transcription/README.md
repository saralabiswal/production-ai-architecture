# Real-time Transcription Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small real-time transcription workflow for blueprint `BP-36`.

It demonstrates stream admission, concurrency limits, ordered chunk buffering, latency degradation, partial transcripts, final transcripts, audit, and idempotency.

## What It Demonstrates

- stream admission before accepting chunks
- active-stream concurrency limits
- ordered audio chunk buffering
- latency-budget degradation
- partial transcript events
- final transcript completion and capacity release
- audit events
- idempotent replay for duplicate stream and chunk requests
- optional AWS Transcribe Streaming and OCI Speech reference adapters

## Module Map

```text
app/
  service.py       stream admission and chunk orchestration
  schemas.py       stream, chunk, session, transcript, and audit dataclasses
  admission.py     concurrent stream capacity gate
  buffer.py        ordered stream buffer
  latency.py       real-time latency policy
  transcriber.py   deterministic streaming transcriber
  audit.py         stream event evidence
  providers/
    aws_transcribe.py   AWS Transcribe Streaming start request shape
    oci_speech.py       OCI Speech transcription job request shape
tests/
  test_real_time_transcription.py
  test_speech_providers.py
```

## Recommended Code Reading Path

1. `tests/test_real_time_transcription.py`: start with stream admission, chunk ordering, and finalization cases.
2. `app/schemas.py`: understand stream, chunk, transcript, and audit objects.
3. `app/service.py`: follow `start_stream()` and `ingest_chunk()`.
4. `app/admission.py`, `app/buffer.py`, `app/latency.py`, and `app/transcriber.py`: read the stream-control pieces.
5. `app/providers/aws_transcribe.py` and `app/providers/oci_speech.py`: compare the cloud speech-provider request shapes.
6. `tests/test_speech_providers.py`: see fake-client tests for provider integration points.

## Run Tests

```bash
python3 -m unittest discover -s examples/ai-gateway/labs/bp-36-real-time-transcription/tests
```

Expected:

```text
Ran 9 tests
OK
```

## Cloud Provider References

- AWS path starts a Transcribe Streaming session with language, sample rate, encoding, and partial-result stabilization.
- OCI path creates a Speech transcription job over Object Storage inputs and output locations.
- The default lab remains offline and deterministic; these adapters show where production speech providers fit.

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/real-time-transcription/diagrams.html)
- [Blueprint BP-36](../../../../docs/blueprints/bp-36-real-time-transcription.md)
