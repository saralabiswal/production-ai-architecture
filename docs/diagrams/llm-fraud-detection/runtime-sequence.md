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
  participant P as Payment Processor
  participant S as Fraud Service
  participant V as Validator
  participant R as Signal Engine
  participant L as LLM Reviewer
  participant D as Decision Policy
  participant C as Case Queue
  participant H as Payment Controls
  participant A as Audit
  P->>S: Transaction event
  S->>S: Check idempotency key
  S->>V: Validate transaction shape
  alt Invalid event
    S->>A: Write policy_denied audit
    S-->>P: policy_denied
  else Valid event
    S->>R: Extract fraud signals
    S->>L: Assess structured evidence
    S->>D: Decide action from signals and assessment
    alt Challenge hold or decline
      S->>C: Create analyst case
    end
    alt Hold
      S->>H: Hold transaction
    else Decline
      S->>H: Decline transaction
    end
    S->>A: Write terminal audit
    S-->>P: Fraud decision
  end
```
