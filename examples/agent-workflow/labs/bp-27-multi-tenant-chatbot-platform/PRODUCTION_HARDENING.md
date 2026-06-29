# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates tenant isolation control flow. A production system needs stronger identity, provisioning, data isolation, quotas, observability, and tenant operations.

Reference code sketch: [production_reference.py](production_reference.py)

## Tenant Isolation

- Carry tenant ID through every request, trace, cache key, audit event, and data query.
- Use row-level security or separate stores where required.
- Keep tenant-specific prompts, tools, indexes, credentials, and quotas isolated.
- Add automated tests for cross-tenant access attempts.

## Platform Operations

- Provide tenant provisioning and deprovisioning workflows.
- Version tenant configuration changes.
- Support tenant-level incident controls and emergency disable.
- Track quota, rate, cost, and quality by tenant.

## Security

- Enforce tenant admin permissions for configuration changes.
- Audit channel, tool, knowledge, and model access.
- Separate customer data from platform telemetry where required.

## Observability

- Track tenant traffic, quota denials, policy denials, no-answer rate, escalation rate, latency, and cost.
