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
  participant Test as test_rate_limiting_cost_management.py
  participant Req as UsageRequest
  participant Service as RateLimitCostService
  participant Plans as TenantPlanRepository
  participant Limiter as FixedWindowRateLimiter
  participant Cost as cost.py
  participant Budget as BudgetLedger
  participant Audit as AuditLog
  Test->>Req: 01. UsageRequest(...)
  Test->>Service: 02. authorize(request)
  Service->>Service: 03. check idempotency cache
  Service->>Plans: 04. get(tenant_id)
  Service->>Limiter: 05. allow(tenant_id, limit)
  Service->>Cost: 06. estimate_cost(request, plan)
  Service->>Budget: 07. reserve(...)
  Service->>Audit: 08. write(...)
  Service-->>Test: 09. GatewayUsageResponse
```
