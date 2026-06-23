# Multi-tenant Chatbot Platform Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [MultiTenantChatbotService.chat()](app/service.py) and [test_multi_tenant_chatbot_platform.py](tests/test_multi_tenant_chatbot_platform.py).

## Mental Model

A multi-tenant chatbot platform is a shared runtime with strict tenant boundaries.

```text
Chat request
  -> idempotency check
  -> tenant config
  -> tenant/channel policy
  -> tenant quota
  -> tenant-scoped knowledge
  -> tenant-branded response
  -> audit
```

The important design rule is that tenant identity must be present before configuration, knowledge, quota, and audit are touched.

## Main Gates

1. **Idempotency gate**: duplicate keys do not consume quota twice.
2. **Tenant gate**: unknown and disabled tenants are denied.
3. **Channel gate**: tenants choose which channels are allowed.
4. **Quota gate**: each tenant has independent message limits.
5. **Knowledge gate**: retrieval is scoped by tenant ID.
6. **Response gate**: branding comes from tenant config.
7. **Audit gate**: terminal outcome is recorded with tenant ID.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main control flow |
| `tenants.py` | Tenant config and quota |
| `policy.py` | Tenant/channel policy |
| `knowledge.py` | Tenant-scoped retrieval |
| `responder.py` | Tenant-branded answer |
| `audit.py` | Tenant decision evidence |

## Learning Exercises

1. Add per-tenant bot personas and tool allowlists.
2. Add per-user quotas inside each tenant.
3. Add tenant-specific retrieval indexes.
4. Add workspace admin configuration changes.
5. Add tenant isolation tests for every data access path.
