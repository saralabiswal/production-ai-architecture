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
  participant Test as test_high_availability_fault_tolerance.py
  participant Req as AvailabilityRequest
  participant Service as HighAvailabilityService
  participant Topology as AvailabilityTopology
  participant Balancer as ZoneAwareLoadBalancer
  participant Worker as GatewayWorker
  participant Audit as AuditLog
  Test->>Req: 01. AvailabilityRequest(...)
  Test->>Service: 02. handle(request)
  Service->>Service: 03. check idempotency cache
  Service->>Topology: 04. unhealthy_critical_dependencies()
  Service->>Topology: 05. unhealthy_noncritical_dependencies()
  Service->>Balancer: 06. choose(excluded)
  Service->>Worker: 07. handle(request, instance)
  opt instance failure
    Service->>Balancer: 08. choose(excluded)
    Service->>Worker: 09. handle(request, next_instance)
  end
  Service->>Audit: 10. write(...)
  Service-->>Test: 11. AvailabilityResponse
```
