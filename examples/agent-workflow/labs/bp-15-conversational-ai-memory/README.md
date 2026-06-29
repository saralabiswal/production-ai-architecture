# Conversational AI Memory Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small conversational memory workflow for blueprint `BP-15`.

It demonstrates how a chat system can remember useful preferences across sessions while keeping consent, deletion, sensitive-data policy, and audit explicit.

## What It Demonstrates

- consent before durable memory is read or written
- clear separation between session context and durable user memory
- relevant memory recall
- explicit memory write policy
- sensitive-memory blocking
- user memory deletion
- terminal audit events
- idempotent replay before duplicate memory writes or audit records

## Module Map

```text
app/
  service.py       memory-aware conversation orchestration
  schemas.py       request, memory, response, and audit dataclasses
  policy.py        consent and sensitive-memory policy
  store.py         ephemeral session store and durable memory store
  responder.py     deterministic response composer
  audit.py         terminal audit events
tests/
  test_conversational_ai_memory.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/agent-workflow/labs/bp-15-conversational-ai-memory/tests
```

Expected:

```text
Ran 7 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/conversational-ai-memory/diagrams.html)
- [Blueprint BP-15](../../../../docs/blueprints/bp-15-conversational-ai-memory.md)
