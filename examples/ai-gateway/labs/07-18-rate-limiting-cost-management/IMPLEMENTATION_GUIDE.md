# Rate Limiting and Cost Management Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [RateLimitCostService.authorize()](app/service.py) and [test_rate_limiting_cost_management.py](tests/test_rate_limiting_cost_management.py).

## Mental Model

Rate limiting and cost management are pre-provider controls.

```text
AI API request
  -> idempotency check
  -> tenant plan lookup
  -> model price validation
  -> request rate limit
  -> token and cost estimate
  -> budget reservation
  -> audit
```

The provider should not be called until the gateway knows the request is within rate and budget limits.

## The Two Controls

| Control | Question Answered |
| --- | --- |
| Rate limiting | Is this tenant sending too many requests right now? |
| Cost management | Can this tenant afford this estimated request today? |

These controls are separate because a tenant can be under the request limit but over budget, or over the request limit with plenty of budget left.

## Main Gates

1. **Idempotency gate**: duplicate keys reuse the original decision.
2. **Plan gate**: unknown tenants are denied.
3. **Model price gate**: unpriced models are denied.
4. **Rate gate**: current-window request bursts are throttled.
5. **Cost gate**: estimated tokens become estimated cents.
6. **Budget gate**: budget is reserved before provider access.
7. **Warning gate**: low remaining budget returns a reason code.
8. **Audit gate**: every terminal decision is recorded.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main control flow |
| `plans.py` | Tenant limits and model prices |
| `rate_limit.py` | Fixed-window limiter |
| `cost.py` | Token and cost estimate |
| `budget.py` | Reservations and remaining budget |
| `audit.py` | Decision evidence |

## Learning Exercises

1. Add per-user limits inside a tenant.
2. Add separate limits by route or model.
3. Add burst plus sustained rate limits.
4. Reconcile estimated cost with actual provider usage.
5. Add alerting when budget crosses 50 percent, 80 percent, and 95 percent.
