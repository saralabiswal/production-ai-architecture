# AI Content Moderation Logical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  User[User Content] --> API[Moderation API]
  API --> Idem[Idempotency Check]
  Idem --> Classifier[Safety Classifier]
  Classifier --> Policy[Channel Policy]
  Policy -->|allow| Allow[Allow]
  Policy -->|review| Review[Review Queue]
  Policy -->|block| Quarantine[Quarantine]
  Policy -->|escalate| Escalation[Escalation Queue]
  Policy --> Strikes[User Strikes]
  Allow --> Audit[Audit]
  Review --> Audit
  Quarantine --> Audit
  Escalation --> Audit
  Audit --> Result[Stable Result]
```

## Read Notes

- Classification creates signals; policy chooses action.
- Block and escalation hide content through quarantine.
- Idempotency protects review queues, strikes, quarantine, and audit from duplicates.
