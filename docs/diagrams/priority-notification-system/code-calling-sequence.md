# Code Calling Sequence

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
  participant Test as test_priority_notification_system.py
  participant Event as NotificationEvent
  participant Service as PriorityNotificationService
  participant Prefs as PreferenceRepository
  participant Dedupe as DedupeStore
  participant Scorer as PriorityScorer
  participant Router as NotificationRouter
  participant Audit as AuditLog
  Test->>Event: 01. NotificationEvent(...)
  Test->>Service: 02. handle(event)
  Service->>Service: 03. check idempotency cache
  Service->>Prefs: 04. get(user_id)
  Service->>Dedupe: 05. duplicate(event)
  Service->>Scorer: 06. score(event, preference)
  Service->>Router: 07. choose(score, preference)
  Service->>Audit: 08. write(...)
  Service-->>Test: 09. NotificationDecision
```
