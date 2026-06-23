# Physical View

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart TB
  Sources[Event Sources] --> Bus[Event Bus]
  Bus --> Service[Notification Decision Service]
  Service --> Preferences[(Preference Store)]
  Service --> Dedupe[(Dedupe Store)]
  Service --> Delivery[Delivery Providers]
  Service --> Digest[(Digest Queue)]
  Service --> Audit[(Audit Store)]
  Users[Users] --> Preferences
```
