# Enterprise Document Q&A Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small, dependency-light enterprise document question answering system for blueprint `BP-03`.

It is intentionally not a generic chatbot over files. The service owns a controlled document Q&A workflow around request policy, document chunking, metadata filters, Access Control List checks, classification checks, citations, freshness, conflict detection, audit, and idempotent replay.

## What It Demonstrates

- enterprise document ingestion
- sentence-like chunking with source controls attached to every chunk
- request policy before retrieval
- metadata-filtered retrieval
- Access Control List group checks
- classification clearance checks
- denied evidence accounting without leaking restricted text
- citation-backed answers
- stale-evidence routing to review
- conflicting-source routing to review
- no-answer behavior when no accessible source exists
- idempotent replay before retrieval and audit

## Module Map

```text
app/
  service.py       document Q&A orchestration and control gates
  schemas.py       document, user, request, citation, answer, audit dataclasses
  chunking.py      tokenization and document-to-chunk conversion
  retrieval.py     in-memory metadata, permission, classification, and score search
  policy.py        request policy checks
  evidence.py      freshness and conflict checks
  generation.py    deterministic extractive answer composer
  audit.py         in-memory audit event collector
tests/
  test_enterprise_document_qa.py
```

## Recommended Code Reading Path

Start with the behavior before reading every helper module:

1. `tests/test_enterprise_document_qa.py`: see the expected enterprise Q&A scenarios.
2. `app/schemas.py`: understand documents, chunks, user context, questions, citations, and answers.
3. `app/service.py`: read `EnterpriseDocumentQaService.answer()` from top to bottom.
4. `app/retrieval.py`: inspect scoring, metadata filters, Access Control List checks, classification, and freshness sorting.
5. `app/chunking.py`: see how source documents become retrievable chunks.
6. `app/evidence.py`: inspect stale-evidence and conflict checks.
7. `app/generation.py`: see where answer composition is isolated from retrieval controls.
8. `app/audit.py`: see the terminal audit event shape.

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Code Calling Sequence](../../../../docs/diagrams/enterprise-document-qa/code-calling-sequence.md)
- [HTML Diagram Viewer](../../../../docs/diagrams/enterprise-document-qa/diagrams.html)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/enterprise-rag/labs/bp-03-enterprise-document-qa/tests
```

Expected result:

```text
Ran 7 tests
OK
```

## Behavior Examples

Accessible answer:

- employee asks about password reset approval
- matching internal document is retrieved
- answer includes a citation to the source document

Restricted document:

- employee asks about a merger plan
- public merger document is cited
- executive-only matching document is counted as denied but not leaked

Metadata filter:

- user asks about leave policy with `department=hr`
- only Human Resources documents are eligible

Stale evidence:

- retrieved document is older than `min_updated_at`
- response status is `needs_review`

Conflicting evidence:

- one source says refund window is 30 days
- another source says refund window is 45 days
- response status is `needs_review`

No accessible source:

- matching source exists but user lacks permission
- response status is `no_answer`
- restricted text is not exposed

Idempotent replay:

- repeated request uses the same idempotency key
- original terminal result is returned with `replayed=true`
- no second audit event is written

## Related Blueprint and Pattern

- [BP-03 Enterprise Document Q&A](../../../../docs/blueprints/bp-03-enterprise-document-qa.md)
- [RAG Systems Pattern](../../../../docs/patterns/rag-systems.md)
- [Diagram Package](../../../../docs/diagrams/enterprise-document-qa/)
- [Enterprise RAG Example](../../)

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
