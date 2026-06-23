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
  participant Test as test_multimodal_search.py
  participant Asset as SearchAsset
  participant Query as SearchQuery
  participant Service as MultiModalSearchService
  participant Policy as policy.py
  participant Index as MultiModalSearchIndex
  participant Scoring as scoring.py
  participant Audit as AuditLog
  Test->>Asset: 01. SearchAsset(...)
  Test->>Service: 02. ingest(assets)
  Test->>Query: 03. SearchQuery(...)
  Test->>Service: 04. search(query)
  Service->>Policy: 05. evaluate_query(query)
  Service->>Index: 06. search(query)
  Index->>Scoring: 07. score_asset(asset, query_tokens)
  Index->>Policy: 08. user_can_access(asset, user)
  Index->>Scoring: 09. hit_from_asset(asset, evidence)
  Index-->>Service: 10. hits, denied_asset_count
  Service->>Audit: 11. write(AuditEvent)
  Service-->>Test: 12. SearchResponse
```
