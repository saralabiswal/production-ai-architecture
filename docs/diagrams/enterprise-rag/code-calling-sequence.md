# Enterprise RAG Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view maps the Enterprise RAG architecture to `examples/enterprise-rag/app/`.

```mermaid
sequenceDiagram
  autonumber
  participant Test as test_enterprise_rag.py
  participant S as EnterpriseRagService
  participant Index as InMemoryRagIndex
  participant Chunk as chunking.py
  participant Retrieve as retrieval.py
  participant Answer as RagAnswer

  Test->>S: 01. ingest(documents)
  S->>Index: 02. ingest(documents)
  Index->>Chunk: 03. chunk_document(document)
  Chunk-->>Index: 04. list[Chunk]
  Test->>S: 05. answer(QueryRequest)
  S->>Index: 06. search(request)
  Index->>Retrieve: 07. _matches_filters(chunk, filters)
  Index-->>S: 08. hits, denied_count
  alt No hits
    S->>Answer: 09a. RagAnswer(no_answer)
    Answer-->>Test: 10a. no_answer
  else Hits found
    S->>S: 09b. _conflicting_refund_windows(hits)
    alt Conflict
      S->>S: 10c. _citation(hit)
      S->>Answer: 11c. RagAnswer(needs_review)
      Answer-->>Test: 12c. needs_review
    else Consistent
      S->>S: 10d. _citation(hit)
      S->>Answer: 11d. RagAnswer(answered)
      Answer-->>Test: 12d. answered
    end
  end
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| 01 | `EnterpriseRagService.ingest()` | Start document ingestion. | `list[Document]`. | Chunks added to index. |
| 02 | `InMemoryRagIndex.ingest()` | Store chunks in the retrieval index. | Documents. | Internal chunk list. |
| 03 | `chunk_document()` | Split document text and attach ACL/metadata. | `Document`. | `list[Chunk]`. |
| 05 | `EnterpriseRagService.answer()` | Orchestrate retrieval and answer shaping. | `QueryRequest`. | `RagAnswer`. |
| 06 | `InMemoryRagIndex.search()` | Apply token scoring, metadata filters, ACL filters, and freshness sorting. | Query request. | Hits and denied count. |
| 09b | `_conflicting_refund_windows()` | Detect conflicting source facts. | Retrieval hits. | Boolean. |
| 10c/10d | `_citation()` | Convert retrieved chunks into citation objects. | `RetrievalHit`. | `Citation`. |
| 09a/11c/11d | `RagAnswer(...)` | Return a stable query response. | Status, answer, citations, conflict flag. | `RagAnswer`. |
