# Legal Document Review Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small legal document review support workflow for blueprint `BP-14`.

It supports counsel review. It does not provide legal advice, final approval, or autonomous contract acceptance.

## What It Demonstrates

- access and classification policy before clause extraction
- counsel-review requirement
- clause extraction
- approved legal playbook retrieval
- risk finding generation
- counsel review packet creation
- audit events
- idempotent replay before duplicate review packets or audit writes

## Module Map

```text
app/
  service.py       legal review orchestration
  schemas.py       document, request, clause, rule, finding, review, response dataclasses
  policy.py        access and counsel-review policy
  clauses.py       deterministic clause extraction
  playbook.py      approved playbook rules
  risk.py          clause risk analysis
  review.py        counsel review queue
  audit.py         terminal audit events
tests/
  test_legal_document_review.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/enterprise-rag/labs/bp-14-legal-document-review/tests
```

Expected:

```text
Ran 7 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/legal-document-review/diagrams.html)
- [Blueprint BP-14](../../../../docs/blueprints/bp-14-legal-document-review.md)
