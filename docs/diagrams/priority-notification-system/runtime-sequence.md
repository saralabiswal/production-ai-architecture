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
  participant E as Event Source
  participant S as Notification Service
  participant P as Preferences
  participant D as Dedupe
  participant R as Router
  participant A as Audit
  E->>S: Submit event
  S->>S: Check idempotency key
  S->>P: Load user preferences
  alt Muted
    S->>A: Write suppressed audit
    S-->>E: suppressed
  else Not muted
    S->>D: Check duplicate source
    S->>S: Score priority
    S->>R: Choose delivery path
    S->>A: Write decision audit
    S-->>E: deliver/digest/suppress
  end
```
