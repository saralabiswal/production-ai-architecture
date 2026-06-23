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
  participant Test as test_ecommerce_ai_search.py
  participant Req as SearchRequest
  participant Service as EcommerceSearchService
  participant Policy as policy.py
  participant Retriever as ProductRetriever
  participant Ranker as ProductRanker
  participant Answer as SearchAnswerComposer
  participant Audit as AuditLog
  Test->>Req: 01. SearchRequest(...)
  Test->>Service: 02. search(request)
  Service->>Service: 03. check idempotency cache
  Service->>Policy: 04. evaluate_request(request)
  Service->>Retriever: 05. retrieve(request)
  Service->>Ranker: 06. rank(request, candidates)
  Service->>Answer: 07. compose(request, ranked)
  Service->>Audit: 08. write(...)
  Service-->>Test: 09. SearchResponse
```
