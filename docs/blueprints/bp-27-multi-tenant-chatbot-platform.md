# BP-27 Multi-tenant AI Chatbot Platform

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

## Metadata

| Field | Value |
| --- | --- |
| ID | BP-27 |
| Area | Agentic AI |
| Difficulty | Hard |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

A multi-tenant chatbot platform lets many tenants run separate assistants on one shared runtime. The central architecture challenge is isolation: tenant configuration, channels, quotas, prompts, tools, knowledge, audit, and cost must stay scoped to the tenant.

Core principle:

> Tenant identity must be resolved and enforced before any tenant-owned state is read or written.

## Core Requirements

- Resolve tenant configuration for every chat request.
- Deny unknown or disabled tenants.
- Enforce tenant-specific channel allowlists.
- Reserve tenant quota before doing expensive work.
- Retrieve only tenant-owned knowledge.
- Compose tenant-branded responses.
- Audit terminal outcomes with tenant ID and source article IDs.
- Replay duplicate requests without duplicate quota or audit writes.

## Logical Architecture

[Logical architecture diagram](../diagrams/multi-tenant-chatbot-platform/logical.md)

```text
Chat request
  -> Tenant config
  -> Tenant and channel policy
  -> Tenant quota
  -> Tenant knowledge
  -> Tenant-branded response
  -> Audit
  -> Chatbot response
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/multi-tenant-chatbot-platform/runtime-sequence.md)

1. Channel sends a chat message.
2. Service checks idempotency key.
3. Tenant registry loads configuration.
4. Policy validates tenant status and channel.
5. Quota service reserves one tenant message.
6. Knowledge retrieval searches tenant-owned articles only.
7. Responder composes a tenant-branded answer.
8. Audit records terminal decision.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Unknown tenant | Return `policy_denied` |
| Tenant disabled | Return `policy_denied` |
| Channel not allowed | Return `policy_denied` |
| Tenant quota exceeded | Return `quota_denied` |
| No tenant knowledge match | Return answered response with no-match reason |
| Duplicate request | Return prior response without duplicate quota |

## Security and Governance

- Scope all configuration, knowledge, tools, cache keys, quotas, and audit records by tenant.
- Add automated cross-tenant access tests.
- Version tenant configuration changes.
- Support emergency tenant disable.
- Separate tenant data from platform telemetry where required.
- Track cost, quality, and policy outcomes per tenant.

## Reference Implementation Shape

The runnable reference lab lives in [examples/agent-workflow/labs/bp-27-multi-tenant-chatbot-platform](../../examples/agent-workflow/labs/bp-27-multi-tenant-chatbot-platform/).

```text
examples/agent-workflow/labs/bp-27-multi-tenant-chatbot-platform/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    tenants.py
    policy.py
    knowledge.py
    responder.py
    audit.py
  tests/
    test_multi_tenant_chatbot_platform.py
```

## Related Material

- [Multi-tenant Chatbot Platform Lab](../../examples/agent-workflow/labs/bp-27-multi-tenant-chatbot-platform/)
- [Multi-tenant Chatbot Platform Diagram Package](../diagrams/multi-tenant-chatbot-platform/)
- [Agent Workflow Example](../../examples/agent-workflow/)
