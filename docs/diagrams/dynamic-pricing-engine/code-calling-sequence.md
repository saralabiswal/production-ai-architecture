# Dynamic Pricing Engine Code Calling Sequence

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
  participant Test as test_dynamic_pricing_engine.py
  participant Req as PricingRequest
  participant Service as DynamicPricingService
  participant Rec as PricingRecommender
  participant Guard as PricingGuardrails
  participant Review as PricingReviewQueue
  participant Audit as AuditLog

  Test->>Req: 01. PricingRequest(...)
  Test->>Service: 02. price(request)
  Service->>Service: 03. check idempotency result
  Service->>Rec: 04. recommend(request)
  Rec-->>Service: 05. PriceRecommendation
  Service->>Guard: 06. evaluate(request, recommendation)
  Guard-->>Service: 07. status, approved_price, reasons
  opt status == needs_review
    Service->>Review: 08. enqueue(request, reasons)
  end
  Service->>Audit: 09. write(request, status, reasons)
  Service-->>Test: 10. PricingDecision
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| 01 | `PricingRequest(...)` | Build one product pricing request. | Product, cost, demand, inventory, competitor, segment. | Request object. |
| 02 | `DynamicPricingService.price()` | Orchestrate recommendation, guardrails, review, and audit. | Pricing request. | Pricing decision. |
| 04 | `PricingRecommender.recommend()` | Produce raw price and reason codes. | Pricing request. | Price recommendation. |
| 06 | `PricingGuardrails.evaluate()` | Enforce margin, fairness, and large-change rules. | Request and recommendation. | Status, price, reasons. |
| 08 | `PricingReviewQueue.enqueue()` | Create human-review packet. | Request and reasons. | Review packet. |
| 09 | `AuditLog.write()` | Persist terminal evidence. | Request, status, reasons. | Audit event. |
