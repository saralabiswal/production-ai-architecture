# Real-time Transcription Physical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart TB
  Client[Audio Client] --> Gateway[Streaming Gateway]
  Gateway --> Admission[Admission Service]
  Gateway --> Buffer[(Stream Buffer)]
  Gateway --> Workers[Transcription Workers]
  Workers --> Provider[Speech-to-Text Provider]
  Workers --> Events[Transcript Event Stream]
  Workers --> Audit[(Audit Store)]
  Ops[Metrics and Traces] --> Gateway
  Ops --> Workers
```

## Design Notes

- The streaming gateway owns connection lifecycle and backpressure.
- Workers can scale horizontally by active stream count.
- Transcript events are streamed back to clients and stored according to retention policy.
