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
  User[Mailbox Owner] --> Service[Email Assistant Service]
  Service --> Idem[Idempotency Check]
  Idem --> Mailbox[Mailbox Lookup]
  Mailbox --> ReqPolicy[Request Policy]
  ReqPolicy --> Intent[Intent Classification]
  Intent --> Context[Context Retrieval]
  Context --> Planner[Action Planner]
  Planner --> ActionPolicy[Action Policy]
  ActionPolicy --> Tools[Safe Tools]
  ActionPolicy --> Draft[Draft Composer]
  Tools --> Draft
  Draft --> Audit[Audit]
  Audit --> Response[Stable Response]
```
