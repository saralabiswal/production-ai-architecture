# Enterprise Document Q&A Code Calling Sequence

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
  participant Test as test_enterprise_document_qa.py
  participant Req as DocumentQuestion
  participant S as EnterpriseDocumentQaService
  participant Policy as policy.py
  participant Index as EnterpriseDocumentIndex
  participant Evidence as evidence.py
  participant Composer as ExtractiveAnswerComposer
  participant Audit as AuditLog
  Test->>Req: 01. DocumentQuestion(...)
  Test->>S: 02. ingest(documents)
  S->>Index: 03. ingest(documents)
  Index->>Index: 04. chunk_document(document)
  Test->>S: 05. answer(request)
  S->>Policy: 06. evaluate_question(request)
  S->>Index: 07. search(request)
  Index->>Index: 08. tokenize(question)
  Index->>Index: 09. apply metadata filters
  Index->>Index: 10. apply Access Control List and classification checks
  Index-->>S: 11. hits, denied_count
  S->>Evidence: 12. stale_chunk_ids(request, hits)
  S->>Evidence: 13. conflicting_refund_windows(hits)
  S->>S: 14. _citation(hit)
  alt denied, no_answer, stale, or conflict
    S->>S: 15a. build terminal response
  else answerable
    S->>Composer: 15b. compose(request, hits, citations)
    Composer-->>S: 16b. answer text
  end
  S->>S: 17. _finish(request, answer)
  S->>Audit: 18. write(AuditEvent)
  S-->>Test: 19. DocumentAnswer
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| `02` | `EnterpriseDocumentQaService.ingest()` | Loads source documents. | `list[EnterpriseDocument]` | None |
| `04` | `chunk_document()` | Creates retrievable chunks with source controls attached. | `EnterpriseDocument` | `list[DocumentChunk]` |
| `05` | `EnterpriseDocumentQaService.answer()` | Orchestrates one document question. | `DocumentQuestion` | `DocumentAnswer` |
| `06` | `evaluate_question()` | Applies pre-retrieval request policy. | `DocumentQuestion` | `PolicyDecision` |
| `07` | `EnterpriseDocumentIndex.search()` | Scores and filters chunks by query, metadata, permissions, and classification. | `DocumentQuestion` | `hits, denied_count` |
| `12` | `stale_chunk_ids()` | Finds evidence older than the request threshold. | Request and hits | `list[str]` |
| `13` | `conflicting_refund_windows()` | Detects contradictory source facts. | Retrieval hits | `bool` |
| `15b` | `ExtractiveAnswerComposer.compose()` | Builds answer from allowed cited evidence. | Request, hits, citations | Answer text |
| `18` | `AuditLog.write()` | Records terminal decision metadata. | `AuditEvent` | None |
