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
  participant S as Search Service
  participant I as Idempotency Store
  participant P as Policy
  participant X as Search Index
  participant A as Access Policy
  participant L as Audit
  C->>S: Search query with modalities and filters
  S->>I: Check idempotency key
  alt Existing result
    I-->>S: Stored response
    S-->>C: Replayed response
  else New request
    S->>P: Validate query, top_k, modalities
    alt Invalid request
      S->>L: Write policy_denied audit
      S-->>C: policy_denied
    else Valid request
      S->>X: Score modality fields and metadata-filtered assets
      X->>A: Check groups and classification for matching assets
      A-->>X: Accessible hits and denied count
      X-->>S: Ranked hits and denied count
      alt No accessible hits
        S->>L: Write no_results audit
        S-->>C: no_results
      else Hits
        S->>L: Write answered audit
        S-->>C: Search hits
      end
    end
  end
```
