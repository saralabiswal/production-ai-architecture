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
  participant S as Legal Review Service
  participant P as Policy
  participant E as Clause Extractor
  participant B as Playbook
  participant R as Risk Analyzer
  participant Q as Review Queue
  participant A as Audit
  C->>S: Submit legal document
  S->>P: Check access and counsel policy
  alt Denied
    S->>A: Audit denial
    S-->>C: policy_denied
  else Allowed
    S->>E: Extract clauses
    S->>B: Retrieve playbook rules
    S->>R: Analyze risks
    S->>Q: Create counsel review packet
    S->>A: Audit review packet
    S-->>C: needs_counsel_review
  end
```
