# Enterprise Retrieval-Augmented Generation Example

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP (minimum viable product)

## Goal

This example implements a small enterprise Retrieval-Augmented Generation system that demonstrates:

- document ingestion
- chunking
- deterministic retrieval scoring
- metadata filtering
- permission-aware retrieval
- citations
- source freshness
- conflict detection

It intentionally avoids external vector database and embedding dependencies. The goal is to make the production control flow easy to study.

## Module Map

```text
app/
  service.py           Retrieval-Augmented Generation orchestration and answer shaping
  schemas.py           document, chunk, query, citation, answer dataclasses
  chunking.py          sentence-like chunking and tokenization
  retrieval.py         in-memory permission-aware retrieval index
  generation.py        answer-generation adapter boundary
  providers/
    aws_bedrock.py     optional Amazon Web Services Bedrock grounded answer generator
    oci_generative_ai.py optional Oracle Cloud Infrastructure Generative AI grounded answer generator
tests/
  test_enterprise_rag.py
```

## Recommended Code Reading Path

1. `app/schemas.py`: understand documents, chunks, query requests, citations, and answers.
2. `app/chunking.py`: see how source documents become retrievable chunks.
3. `app/retrieval.py`: follow permission filtering, metadata filtering, scoring, and freshness sorting.
4. `app/service.py`: read `EnterpriseRagService.answer()` to see citations and conflict handling.
5. `app/generation.py`: see where final answer generation is isolated.
6. `app/providers/aws_bedrock.py` and `app/providers/oci_generative_ai.py`: compare optional cloud answer-generation Application Programming Interfaces.
7. `tests/test_enterprise_rag.py`: connect each production behavior to an executable test.

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/enterprise-rag/tests
```

Expected result:

```text
Ran 7 tests
OK
```

## Behavior Examples

- A support user cannot retrieve legal-only chunks.
- Metadata filters restrict retrieval scope.
- Answers include citations with document and chunk IDs.
- Conflicting source facts return `needs_review`.
- Newer chunks win when retrieval scores tie.

## Diagrams

- [Diagram Package](../../docs/diagrams/enterprise-rag/)
- [HyperText Markup Language Diagram Viewer](../../docs/diagrams/enterprise-rag/diagrams.html)

## Labs

| Blueprint | Lab | Purpose |
| --- | --- | --- |
| `BP-03` | [Enterprise Document Q&A](labs/bp-03-enterprise-document-qa/) | Permission-aware document question answering with citations, freshness, conflicts, no-answer behavior, and audit. |
| `BP-07` | [Multi-modal Search](labs/bp-07-multimodal-search/) | Text, image, audio, and video search with modality filters, score fusion, access control, denied-result accounting, and audit. |
| `BP-11` | [Unstructured Document Extraction](labs/bp-11-unstructured-document-extraction/) | Access policy, parsing/OCR boundary, document classification, schema extraction, validation, review, audit, and idempotency. |
| `BP-14` | [Legal Document Review](labs/bp-14-legal-document-review/) | Access policy, clause extraction, approved playbooks, risk findings, counsel review packets, audit, and idempotency. |
| `BP-23` | [E-commerce AI Search](labs/bp-23-ecommerce-ai-search/) | Product retrieval, search policy, stock filtering, preference ranking, grounded answers, audit, and idempotency. |
| `BP-25` | [Conflicting-source RAG](labs/bp-25-conflicting-source-rag/) | Permission-aware retrieval, claim extraction, conflict detection, needs-review responses, citations, audit, and idempotency. |
| `BP-28` | [Meeting Summarizer](labs/bp-28-meeting-summarizer/) | Meeting access, bulk queueing, transcript chunking, map-reduce summaries, action items, audit, and idempotency. |
| `BP-31` | [Financial Document Processing](labs/bp-31-financial-document-processing/) | Access policy, document classification, field extraction, validation, review routing, audit, and idempotency. |

## Related Blueprints

- `BP-03` Enterprise document question answering
- [BP-07 Multi-modal search](../../docs/blueprints/bp-07-multimodal-search.md)
- [BP-11 Document extraction](../../docs/blueprints/bp-11-unstructured-document-extraction.md)
- [BP-14 Legal document review](../../docs/blueprints/bp-14-legal-document-review.md)
- [BP-23 E-commerce search](../../docs/blueprints/bp-23-ecommerce-ai-search.md)
- [BP-25 Conflicting-source Retrieval-Augmented Generation](../../docs/blueprints/bp-25-conflicting-source-rag.md)
- [BP-28 Meeting summarizer](../../docs/blueprints/bp-28-meeting-summarizer.md)
- [BP-31 Financial document processing](../../docs/blueprints/bp-31-financial-document-processing.md)

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
