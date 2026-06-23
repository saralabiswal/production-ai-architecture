# Runtime Sequence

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
  participant C as Client
  participant S as Extraction Service
  participant P as Policy
  participant R as Parser OCR
  participant T as Type Classifier
  participant E as Field Extractor
  participant V as Validator
  participant Q as Review Queue
  participant A as Audit
  C->>S: Submit extraction request
  S->>S: Check idempotency key
  S->>P: Validate schema and access
  alt Policy denied
    S->>A: Write policy_denied audit
    S-->>C: policy_denied
  else Allowed
    S->>R: Parse text or OCR
    S->>T: Detect document type
    S->>E: Extract schema fields
    S->>V: Validate required fields and confidence
    alt Needs review
      S->>Q: Create review packet
      S->>A: Write needs_review audit
      S-->>C: needs_review
    else Valid
      S->>A: Write extracted audit
      S-->>C: extracted fields
    end
  end
```
