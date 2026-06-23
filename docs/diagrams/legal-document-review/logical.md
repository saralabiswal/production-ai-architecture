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
  Request[Legal Review Request] --> Service[Legal Review Service]
  Service --> Policy[Access and Counsel Policy]
  Policy --> Clauses[Clause Extraction]
  Clauses --> Playbook[Approved Playbook]
  Playbook --> Risk[Risk Analysis]
  Risk --> Review[Counsel Review Packet]
  Review --> Audit[Audit]
  Audit --> Response[Stable Review Response]
```
