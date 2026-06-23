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
  Request[Extraction Request] --> Service[Extraction Service]
  Service --> Idem[Idempotency Check]
  Idem --> Policy[Access and Schema Policy]
  Policy --> Parser[Parser and OCR Boundary]
  Parser --> Classifier[Document Type Classifier]
  Classifier --> Extractor[Schema Field Extractor]
  Extractor --> Validator[Schema and Confidence Validator]
  Validator --> Review[Human Review Queue]
  Validator --> Audit[Audit]
  Review --> Audit
  Audit --> Response[Stable Extraction Response]
```
