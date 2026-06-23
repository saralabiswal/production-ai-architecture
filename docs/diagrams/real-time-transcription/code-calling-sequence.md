# Real-time Transcription Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
sequenceDiagram
  autonumber
  participant Test as test_real_time_transcription.py
  participant Start as StreamStartRequest
  participant Chunk as AudioChunk
  participant Service as RealTimeTranscriptionService
  participant Admission as StreamAdmissionController
  participant Buffer as StreamBufferStore
  participant Latency as TranscriptionLatencyPolicy
  participant Transcriber as StreamingTranscriber
  participant Audit as AuditLog

  Test->>Start: 01. StreamStartRequest(...)
  Test->>Service: 02. start_stream(request)
  Service->>Admission: 03. admit(stream_id)
  Service->>Buffer: 04. create(request)
  Service->>Audit: 05. write(started, status, reasons)
  Test->>Chunk: 06. AudioChunk(...)
  Test->>Service: 07. ingest_chunk(chunk)
  Service->>Latency: 08. evaluate(session, chunk)
  Service->>Buffer: 09. append(session, chunk)
  Service->>Transcriber: 10. transcribe(session, final)
  opt final chunk
    Service->>Admission: 11. release(stream_id)
  end
  Service->>Audit: 12. write(event_type, status, reasons)
  Service-->>Test: 13. TranscriptEvent
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| 02 | `RealTimeTranscriptionService.start_stream()` | Admit stream and create session. | Stream start request. | Transcript event. |
| 03 | `StreamAdmissionController.admit()` | Enforce active stream limit. | Stream ID. | Allowed flag and reasons. |
| 04 | `StreamBufferStore.create()` | Create stream state. | Start request. | Stream session. |
| 07 | `RealTimeTranscriptionService.ingest_chunk()` | Process one audio chunk. | Audio chunk. | Transcript event. |
| 08 | `TranscriptionLatencyPolicy.evaluate()` | Mark degraded streams. | Session and chunk. | Reason codes. |
| 09 | `StreamBufferStore.append()` | Enforce chunk ordering. | Session and chunk. | Buffered flag and reasons. |
| 10 | `StreamingTranscriber.transcribe()` | Produce partial or final transcript. | Session and final flag. | Transcript text. |
| 12 | `AuditLog.write()` | Persist stream evidence. | Stream, event, status, reasons. | Audit event. |
