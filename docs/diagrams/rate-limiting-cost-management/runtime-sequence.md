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
  participant S as Rate Cost Service
  participant P as Plan Service
  participant R as Rate Limiter
  participant E as Cost Estimator
  participant B as Budget Ledger
  participant A as Audit
  C->>S: Submit AI API request
  S->>S: Check idempotency key
  S->>P: Load tenant plan
  alt Unknown tenant or model
    S->>A: Write policy_denied audit
    S-->>C: policy_denied
  else Known tenant
    S->>R: Reserve request in current window
    alt Over request rate
      S->>A: Write rate_limited audit
      S-->>C: rate_limited
    else Under request rate
      S->>E: Estimate tokens and cost
      S->>B: Reserve budget
      alt Budget exhausted
        S->>A: Write budget_denied audit
        S-->>C: budget_denied
      else Budget reserved
        S->>A: Write allowed audit
        S-->>C: allowed
      end
    end
  end
```
