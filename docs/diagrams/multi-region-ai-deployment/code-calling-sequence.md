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
  participant Test as test_multi_region_ai_deployment.py
  participant Req as RegionRequest
  participant Service as MultiRegionDeploymentService
  participant Router as MultiRegionRouter
  participant Residency as residency.py
  participant Topology as RegionTopology
  participant Provider as RegionalProvider
  participant Audit as AuditLog
  Test->>Req: 01. RegionRequest(...)
  Test->>Service: 02. handle(request)
  Service->>Service: 03. check idempotency cache
  Service->>Router: 04. choose(request)
  Router->>Topology: 05. all()
  Router->>Residency: 06. eligible_regions(...)
  Service->>Provider: 07. generate(request, selected_region_id)
  Service->>Audit: 08. write(...)
  Service-->>Test: 09. RegionResponse
```
