# E-commerce AI Search Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small product search workflow for blueprint `BP-23`.

It demonstrates how AI search should retrieve product evidence, filter unavailable items, rank with preferences, and compose a grounded shopping answer.

## What It Demonstrates

- product catalog representation
- query tokenization
- policy denial for blocked intent
- candidate retrieval
- category filtering
- in-stock filtering
- preference and value ranking
- grounded answer composition
- audit events
- idempotent replay before duplicate audit writes

## Module Map

```text
app/
  service.py       search orchestration
  schemas.py       product, request, hit, response, audit dataclasses
  catalog.py       product catalog and searchable terms
  text.py          deterministic tokenization
  policy.py        blocked search intent policy
  retrieval.py     candidate retrieval
  ranking.py       stock, preference, and value ranking
  answer.py        grounded answer composer
  audit.py         terminal search events
tests/
  test_ecommerce_ai_search.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/enterprise-rag/labs/bp-23-ecommerce-ai-search/tests
```

Expected:

```text
Ran 7 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/ecommerce-ai-search/diagrams.html)
- [Blueprint BP-23](../../../../docs/blueprints/bp-23-ecommerce-ai-search.md)
