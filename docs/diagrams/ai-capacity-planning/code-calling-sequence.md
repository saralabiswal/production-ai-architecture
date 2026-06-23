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
  participant Test as test_ai_capacity_planning.py
  participant Req as CapacityRequest
  participant Service as CapacityPlanningService
  participant Pools as CapacityPoolRepository
  participant Calc as calculator.py
  participant Audit as AuditLog
  Test->>Req: 01. CapacityRequest(...)
  Test->>Service: 02. plan(request)
  Service->>Service: 03. check idempotency cache
  Service->>Pools: 04. get(route_id)
  Service->>Calc: 05. build_plan(forecast, pool, headroom)
  Service->>Audit: 06. write(...)
  Service-->>Test: 07. CapacityResponse
```
