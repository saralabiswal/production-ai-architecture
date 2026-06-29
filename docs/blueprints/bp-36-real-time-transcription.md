# BP-36 Real-time AI Transcription for Concurrent Audio Streams

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

## Metadata

| Field | Value |
| --- | --- |
| ID | BP-36 |
| Area | AI System Design |
| Difficulty | Hard |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

Real-time transcription converts concurrent audio streams into partial and final transcript events. The speech-to-text model is only one part of the system. Production architecture must manage stream admission, ordering, latency, provider routing, finalization, retention, and audit.

Core principle:

> Real-time transcription is stream control around a speech-to-text provider.

## Core Requirements

- Admit streams based on tenant and global capacity.
- Accept ordered audio chunks.
- Emit partial transcript events during the stream.
- Emit final transcript events when the stream ends.
- Mark streams degraded when latency budget is exceeded.
- Release capacity after final transcript.
- Reject unknown, closed, duplicate, or out-of-order chunks.
- Audit admission, transcript, rejection, and finalization events.
- Replay duplicate stream and chunk requests idempotently.

## Logical Architecture

[Logical architecture diagram](../diagrams/real-time-transcription/logical.md)

```text
Stream start
  -> admission control
  -> stream session
  -> ordered chunks
  -> latency policy
  -> speech-to-text provider
  -> partial/final transcript events
  -> audit
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/real-time-transcription/runtime-sequence.md)

1. Client starts a stream.
2. Service checks idempotency and admission capacity.
3. Accepted stream creates session state.
4. Client sends ordered chunks.
5. Latency policy evaluates each chunk.
6. Buffer stores chunks by sequence.
7. Transcriber emits partial or final transcript.
8. Final transcript releases capacity.
9. Audit records every event.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Capacity exceeded | Return `rejected` with `concurrency_limit_exceeded` |
| Unknown stream | Return `rejected` |
| Out-of-order chunk | Return `rejected` |
| Latency over budget | Return degraded transcript event |
| Final chunk | Return final transcript and release capacity |
| Duplicate request | Return prior event with replay flag |

## Security and Governance

- Enforce tenant-specific stream quotas.
- Apply residency and retention policy to audio and transcript data.
- Minimize raw audio storage.
- Encrypt stored audio and transcripts.
- Track provider, model version, locale, latency, and confidence.
- Audit access to transcripts and replay data.

## Reference Implementation Shape

The runnable reference lab lives in [examples/ai-gateway/labs/bp-36-real-time-transcription](../../examples/ai-gateway/labs/bp-36-real-time-transcription/).

```text
examples/ai-gateway/labs/bp-36-real-time-transcription/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    admission.py
    buffer.py
    latency.py
    transcriber.py
    audit.py
  tests/
    test_real_time_transcription.py
```

## Related Material

- [Real-time Transcription Lab](../../examples/ai-gateway/labs/bp-36-real-time-transcription/)
- [Real-time Transcription Diagram Package](../diagrams/real-time-transcription/)
- [AI Gateway Example](../../examples/ai-gateway/)
