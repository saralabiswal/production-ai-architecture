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
  participant S as Medical Assistant
  participant P as Intake Policy
  participant X as Signal Extractor
  participant G as Guidance Store
  participant T as Triage Policy
  participant R as Review Queue
  participant A as Audit
  C->>S: Submit symptom intake
  S->>S: Check idempotency key
  S->>P: Validate consent and request shape
  alt Policy denied
    S->>A: Write policy_denied audit
    S-->>C: policy_denied
  else Allowed
    S->>X: Extract non-diagnostic signals
    S->>G: Retrieve approved guidance
    S->>T: Decide emergency or clinician review
    alt Review or emergency route
      S->>R: Create clinician review packet
    end
    S->>A: Write terminal audit
    S-->>C: Triage response
  end
```
