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
  Channels[Web SMS Apps] --> API[Chatbot Platform API]
  API --> Identity[Identity and Tenant Resolver]
  API --> Config[(Tenant Config Store)]
  API --> Quota[(Tenant Quota Store)]
  API --> Knowledge[(Tenant Knowledge Indexes)]
  API --> Model[Model Gateway]
  API --> Audit[(Audit Store)]
  Admin[Tenant Admin] --> Config
```
