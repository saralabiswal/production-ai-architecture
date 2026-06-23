# Logical View

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  Event[Transaction Event] --> Service[Fraud Detection Service]
  Service --> Idem[Idempotency Check]
  Idem --> Validate[Transaction Validation]
  Validate --> Signals[Deterministic Fraud Signals]
  Signals --> LLM[LLM-style Reviewer]
  LLM --> Policy[Fraud Decision Policy]
  Policy --> Case[Analyst Case Queue]
  Policy --> Controls[Payment Controls]
  Case --> Audit[Audit]
  Controls --> Audit
  Policy --> Audit
  Audit --> Response[Stable Fraud Decision]
```
