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
  Request[Document Request] --> Service[Financial Processing Service]
  Service --> Policy[Access Policy]
  Policy --> Classify[Document Classification]
  Classify --> Extract[Field Extraction]
  Extract --> Validate[Validation and Risk]
  Validate --> Review[Human Review]
  Validate --> Audit[Audit]
  Review --> Audit
  Audit --> Response[Processing Response]
```
