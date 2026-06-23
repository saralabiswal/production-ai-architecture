# Real-time Transcription Logical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  Start[Stream Start] --> Admission[Admission Control]
  Admission --> Session[Stream Session]
  Session --> Chunks[Ordered Chunks]
  Chunks --> Latency[Latency Policy]
  Latency --> Transcriber[Speech-to-Text Provider]
  Transcriber --> Partial[Partial Transcript]
  Transcriber --> Final[Final Transcript]
  Partial --> Audit[Audit]
  Final --> Audit
  Audit --> Client[Transcript Events]
```

## Design Notes

- Admission runs before chunks are accepted.
- Ordered buffering keeps transcript state deterministic.
- Latency policy marks degraded streams.
- Final chunks release stream capacity.
