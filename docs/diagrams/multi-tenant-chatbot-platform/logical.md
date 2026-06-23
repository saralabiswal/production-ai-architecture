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
  Request[Chat Request] --> Service[Multi-tenant Chatbot Service]
  Service --> Tenant[Tenant Config]
  Tenant --> Policy[Tenant and Channel Policy]
  Policy --> Quota[Tenant Quota]
  Quota --> Knowledge[Tenant Knowledge]
  Knowledge --> Response[Tenant-branded Response]
  Response --> Audit[Audit]
  Audit --> Result[Chatbot Response]
```
