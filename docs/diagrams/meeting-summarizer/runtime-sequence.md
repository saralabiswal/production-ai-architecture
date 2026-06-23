# Runtime Sequence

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
  participant S as Summarizer
  participant P as Policy
  participant Q as Scheduler
  participant H as Chunker
  participant M as Chunk Summarizer
  participant R as Reducer
  participant A as Audit
  C->>S: Submit meeting summary job
  S->>S: Check idempotency key
  S->>P: Validate access and priority
  alt Denied
    S->>A: Write policy_denied audit
    S-->>C: policy_denied
  else Bulk
    S->>Q: Enqueue job
    S->>A: Write queued audit
    S-->>C: queued
  else Normal
    S->>H: Chunk transcript
    S->>M: Summarize chunks
    S->>R: Reduce final summary
    S->>A: Write completed audit
    S-->>C: Summary response
  end
```
