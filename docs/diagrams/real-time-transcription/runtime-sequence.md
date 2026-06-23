# Real-time Transcription Runtime Sequence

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
  participant C as Client
  participant S as Transcription Service
  participant A as Admission
  participant B as Buffer
  participant L as Latency Policy
  participant T as Transcriber
  participant U as Audit

  C->>S: Start stream
  S->>S: Check stream idempotency
  S->>A: Admit stream
  alt Capacity exceeded
    S->>U: Write rejected event
    S-->>C: rejected
  else Accepted
    S->>B: Create stream session
    S->>U: Write accepted event
    S-->>C: accepted
  end
  C->>S: Send audio chunk
  S->>S: Check chunk idempotency
  S->>L: Check latency budget
  S->>B: Append ordered chunk
  S->>T: Transcribe buffered chunks
  alt Final chunk
    S->>A: Release stream capacity
    S->>U: Write final event
    S-->>C: final transcript
  else Partial chunk
    S->>U: Write partial event
    S-->>C: partial transcript
  end
```

## Design Notes

- Stream starts and chunks have separate idempotency keys.
- Releasing capacity on final transcript allows new streams to start.
- Latency degradation is attached to transcript events through reason codes.
