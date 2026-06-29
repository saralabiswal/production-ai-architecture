# Financial Document Processing Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small governed financial document processing workflow for blueprint `BP-31`.

It demonstrates access policy, document classification, field extraction, validation, risk review, audit, and idempotency.

## What It Demonstrates

- tenant and access policy
- document classification
- deterministic field extraction
- required-field validation
- large-amount review routing
- unknown document review
- audit events
- idempotent replay before duplicate review or audit writes

## Module Map

```text
app/
  service.py       financial document orchestration
  schemas.py       document, request, field, review, response, audit dataclasses
  policy.py        tenant, access, and classification policy
  classifier.py    document type classification
  extraction.py    field extraction
  validation.py    required-field and risk validation
  review.py        human-review queue
  audit.py         terminal processing events
tests/
  test_financial_document_processing.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/enterprise-rag/labs/bp-31-financial-document-processing/tests
```

Expected:

```text
Ran 7 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/financial-document-processing/diagrams.html)
- [Blueprint BP-31](../../../../docs/blueprints/bp-31-financial-document-processing.md)
