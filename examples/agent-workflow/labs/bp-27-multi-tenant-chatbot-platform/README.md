# Multi-tenant Chatbot Platform Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small multi-tenant chatbot platform for blueprint `BP-27`.

It demonstrates how tenant configuration, allowed channels, tenant-scoped knowledge, quota, response branding, audit, and idempotency fit together.

## What It Demonstrates

- tenant configuration lookup
- disabled-tenant denial
- channel allowlist policy
- tenant message quota
- tenant-scoped knowledge retrieval
- tenant-branded responses
- no cross-tenant knowledge leakage
- audit events
- idempotent replay before duplicate quota or audit writes

## Module Map

```text
app/
  service.py       multi-tenant chatbot orchestration
  schemas.py       config, request, knowledge, response, audit dataclasses
  tenants.py       tenant registry and quota
  policy.py        tenant and channel policy
  knowledge.py     tenant-scoped knowledge retrieval
  responder.py     tenant-branded response composer
  audit.py         terminal chatbot events
tests/
  test_multi_tenant_chatbot_platform.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/agent-workflow/labs/bp-27-multi-tenant-chatbot-platform/tests
```

Expected:

```text
Ran 7 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/multi-tenant-chatbot-platform/diagrams.html)
- [Blueprint BP-27](../../../../docs/blueprints/bp-27-multi-tenant-chatbot-platform.md)
