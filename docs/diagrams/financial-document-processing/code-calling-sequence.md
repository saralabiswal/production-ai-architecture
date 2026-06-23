# Code Calling Sequence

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
  participant Test as test_financial_document_processing.py
  participant Req as ProcessingRequest
  participant Service as FinancialDocumentProcessingService
  participant Policy as policy.py
  participant Classifier as DocumentClassifier
  participant Extractor as FieldExtractor
  participant Validator as FinancialValidator
  participant Review as ReviewQueue
  participant Audit as AuditLog
  Test->>Req: 01. ProcessingRequest(...)
  Test->>Service: 02. process(request)
  Service->>Service: 03. check idempotency cache
  Service->>Policy: 04. evaluate_request(request)
  Service->>Classifier: 05. classify(document)
  Service->>Extractor: 06. extract(document, document_type)
  Service->>Validator: 07. validate(document_type, fields)
  opt validation reasons
    Service->>Review: 08. enqueue(document, reasons)
  end
  Service->>Audit: 09. write(...)
  Service-->>Test: 10. ProcessingResponse
```
