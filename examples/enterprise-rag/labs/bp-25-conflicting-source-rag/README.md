# Conflicting-source RAG Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small Retrieval-Augmented Generation workflow for blueprint `BP-25`.

It demonstrates how a system can detect conflicting source claims and route the answer to review instead of forcing a single unsupported answer.

## What It Demonstrates

- permission-aware source retrieval
- simple claim extraction
- conflict grouping
- needs-review response when claims disagree
- normal answer when claims agree
- no-answer behavior when evidence is absent
- audit events
- idempotent replay before duplicate audit writes

## Module Map

```text
app/
  service.py       conflict-aware RAG orchestration
  schemas.py       source, request, evidence, conflict, response, audit dataclasses
  corpus.py        source documents with intentional conflicts
  text.py          tokenization and claim extraction
  retrieval.py     permission-aware retrieval
  conflicts.py     claim grouping and conflict detection
  answer.py        conflict-aware answer composer
  audit.py         terminal RAG events
tests/
  test_conflicting_source_rag.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/enterprise-rag/labs/bp-25-conflicting-source-rag/tests
```

Expected:

```text
Ran 7 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/conflicting-source-rag/diagrams.html)
- [Blueprint BP-25](../../../../docs/blueprints/bp-25-conflicting-source-rag.md)
