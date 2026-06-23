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
  Source[Enterprise Sources] --> Ingest[Ingestion Service]
  Ingest --> Storage[(Document Storage)]
  Storage --> API[Extraction API]
  API --> Service[Extraction Orchestrator]
  Service --> Permission[Permission Service]
  Service --> Parser[Parser OCR Layout Service]
  Service --> Classifier[Document Classifier]
  Service --> Model[Schema Extraction Model]
  Service --> Validator[Validation Engine]
  Service --> Review[Human Review Queue]
  Service --> Records[(Structured Record Store)]
  Service --> Audit[(Audit Store)]
  Service --> Metrics[Metrics and Traces]
```
