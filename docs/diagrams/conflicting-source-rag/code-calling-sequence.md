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
  participant Test as test_conflicting_source_rag.py
  participant Req as RagRequest
  participant Service as ConflictingSourceRagService
  participant Retriever as EvidenceRetriever
  participant Detector as ConflictDetector
  participant Composer as ConflictAwareAnswerComposer
  participant Audit as AuditLog
  Test->>Req: 01. RagRequest(...)
  Test->>Service: 02. answer(request)
  Service->>Service: 03. check idempotency cache
  Service->>Retriever: 04. retrieve(request)
  Service->>Detector: 05. analyze(chunks)
  Service->>Composer: 06. compose(request, chunks, report)
  Service->>Audit: 07. write(...)
  Service-->>Test: 08. RagResponse
```
