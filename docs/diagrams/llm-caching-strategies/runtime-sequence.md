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
  participant S as Cache Service
  participant P as Policy
  participant X as Exact Cache
  participant M as Semantic Cache
  participant L as LLM Provider
  participant A as Audit
  C->>S: Submit gateway request
  S->>S: Check idempotency key
  S->>P: Evaluate cache policy
  alt Cache bypass
    S->>L: Generate response
    S->>A: Write cache_bypass audit
    S-->>C: Provider response
  else Cache allowed
    S->>X: Exact lookup
    alt Exact hit
      S->>A: Write cache_hit audit
      S-->>C: Cached response
    else Exact miss
      S->>M: Optional semantic lookup
      alt Semantic hit
        S->>A: Write cache_hit audit
        S-->>C: Cached response
      else Cache miss
        S->>L: Generate response
        S->>X: Store eligible response
        S->>A: Write cache_miss audit
        S-->>C: Provider response
      end
    end
  end
```
