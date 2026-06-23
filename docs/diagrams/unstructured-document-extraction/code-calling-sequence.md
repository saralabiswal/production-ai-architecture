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
  participant Test as test_unstructured_document_extraction.py
  participant Doc as SourceDocument
  participant Req as ExtractionRequest
  participant Service as UnstructuredDocumentExtractionService
  participant Policy as policy.py
  participant Parser as DocumentParser
  participant Classifier as DocumentTypeClassifier
  participant Extractor as SchemaFieldExtractor
  participant Validator as validation.py
  participant Review as ExtractionReviewQueue
  participant Audit as AuditLog
  Test->>Doc: 01. SourceDocument(...)
  Test->>Req: 02. ExtractionRequest(...)
  Test->>Service: 03. extract(request)
  Service->>Policy: 04. evaluate_request(request)
  Service->>Parser: 05. parse(document)
  Service->>Classifier: 06. classify(parsed)
  Service->>Extractor: 07. extract(parsed, target_schema)
  Service->>Validator: 08. validate_extraction(...)
  opt needs review
    Service->>Review: 09. add(...)
  end
  Service->>Audit: 10. write(...)
  Service-->>Test: 11. ExtractionResult
```
