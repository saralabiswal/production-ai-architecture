# Enterprise RAG Runtime Sequence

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
  participant U as User
  participant R as RAG Service
  participant I as Chunk Index
  participant A as ACL Filter
  participant S as Scorer
  participant C as Conflict Detector
  participant B as Answer Builder

  U->>R: Submit query with groups and filters
  R->>I: Search candidate chunks
  I-->>R: Matching chunks
  R->>A: Apply metadata and ACL filters

  alt No accessible chunks
    A-->>R: no allowed hits
    R-->>U: no_answer with denied count
  else Accessible chunks
    A-->>S: allowed chunks
    S-->>R: ranked hits by score and freshness
    R->>C: Detect conflicting facts
    alt Conflict found
      C-->>R: conflict_detected
      R-->>U: needs_review with citations
    else No conflict
      C-->>R: consistent sources
      R->>B: Build grounded answer and citations
      B-->>R: answer payload
      R-->>U: answered with citations
    end
  end
```
