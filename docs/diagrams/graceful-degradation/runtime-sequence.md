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
  participant S as Degradation Service
  participant M as Model
  participant K as Cache
  participant R as Review
  participant T as Template
  participant A as Audit
  C->>S: Submit request
  S->>S: Check idempotency key
  S->>M: Call preferred model
  alt Model succeeds
    S->>K: Store last-known-good response
    S->>A: Write completed audit
    S-->>C: completed
  else Model unavailable
    S->>K: Try cached response
    alt Cache hit
      S->>A: Write degraded cache audit
      S-->>C: degraded cache
    else No cache
      alt High risk
        S->>R: Queue review
        S->>A: Write queued audit
        S-->>C: queued_review
      else Low risk
        S->>T: Render template
        S->>A: Write degraded template audit
        S-->>C: degraded template
      end
    end
  end
```
