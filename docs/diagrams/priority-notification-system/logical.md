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
  Event[Notification Event] --> Service[Priority Notification Service]
  Service --> Preferences[User Preferences]
  Preferences --> Mute[Muted Type Policy]
  Mute --> Dedupe[Deduplication]
  Dedupe --> Score[Priority Scoring]
  Score --> Route[Deliver Digest Suppress]
  Route --> Audit[Audit]
  Audit --> Decision[Notification Decision]
```
