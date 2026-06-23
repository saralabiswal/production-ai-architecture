# Governance Moderation Runtime Sequence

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
  participant S as Moderation Service
  participant M as Classifier
  participant P as Policy
  participant E as Evidence Builder
  participant R as Review Queue
  participant A as Audit

  C->>S: Submit content
  S->>M: classify(content)
  M-->>S: category, severity, matched terms
  S->>P: decide(classification)
  P-->>S: action and reason codes

  alt Allow
    S->>A: Write allow audit
    S-->>C: allow
  else Block
    S->>E: Build evidence packet
    S->>A: Write block audit
    S-->>C: block with evidence reference
  else Review
    S->>E: Build evidence packet
    S->>R: Queue pending review
    S->>A: Write review audit
    S-->>C: review
  else Escalate
    S->>E: Build evidence packet
    S->>R: Queue escalated review
    S->>A: Write escalation audit
    S-->>C: escalate
  end

  opt Appeal
    C->>S: appeal(content_id, reason)
    S->>E: Build appeal evidence
    S->>R: Queue appeal review
    S->>A: Write appeal audit
    S-->>C: appeal_pending
  end
```
