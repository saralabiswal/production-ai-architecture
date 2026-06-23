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
  User[Finance User] --> API[Document Processing API]
  API --> Access[Access Service]
  API --> Storage[(Document Store)]
  API --> Parser[OCR and Parser]
  API --> Validator[Financial Validator]
  API --> Review[Review Workflow]
  API --> Output[(Structured Output Store)]
  API --> Audit[(Audit Store)]
  Reviewer[Reviewer] --> Review
```
