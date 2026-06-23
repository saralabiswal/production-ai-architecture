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
  participant Test as test_legal_document_review.py
  participant Req as LegalReviewRequest
  participant Service as LegalDocumentReviewService
  participant Policy as policy.py
  participant Extractor as ClauseExtractor
  participant Playbook as LegalPlaybook
  participant Risk as LegalRiskAnalyzer
  participant Review as CounselReviewQueue
  participant Audit as AuditLog
  Test->>Req: 01. LegalReviewRequest(...)
  Test->>Service: 02. review(request)
  Service->>Policy: 03. evaluate_request(request)
  Service->>Extractor: 04. extract(document)
  Service->>Playbook: 05. rules_for(clause_types)
  Service->>Risk: 06. analyze(clauses, rules)
  Service->>Review: 07. add(...)
  Service->>Audit: 08. write(...)
  Service-->>Test: 09. LegalReviewResult
```
