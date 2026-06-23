# Enterprise Retrieval-Augmented Generation Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the Enterprise Retrieval-Augmented Generation example as an implementation.

Use it with:

- [README.md](README.md) for quick start and behavior summary
- [Code Calling Sequence](../../docs/diagrams/enterprise-rag/code-calling-sequence.md) for the numbered runtime flow
- [EnterpriseRagService.answer()](app/service.py) as the main query path
- [test_enterprise_rag.py](tests/test_enterprise_rag.py) as executable proof of behavior

## Mental Model

Enterprise Retrieval-Augmented Generation is not just search plus a Large Language Model. The production-sensitive part is controlling which sources can be retrieved, preserving citations, respecting freshness, and detecting source conflicts.

This MVP (minimum viable product) uses deterministic token overlap instead of embeddings so the control behavior is visible.

```text
Documents
  -> chunking with Access Control List groups and metadata
  -> in-memory retrieval index
  -> query with groups and filters
  -> metadata filter
  -> Access Control List filter
  -> score and freshness sort
  -> citations
  -> answer / no_answer / needs_review
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [app/schemas.py](app/schemas.py) | Documents, chunks, query requests, citations, retrieval hits, answers. | You want the data shapes. |
| [app/chunking.py](app/chunking.py) | Tokenization and document chunking. | You want to see how documents become retrievable chunks. |
| [app/retrieval.py](app/retrieval.py) | Permission-aware retrieval index. | You want Access Control List, metadata filtering, scoring, and freshness sorting. |
| [app/service.py](app/service.py) | Retrieval-Augmented Generation orchestration and answer shaping. | You want no-answer, citation, and conflict behavior. |
| [app/generation.py](app/generation.py) | Answer-generation adapter boundary. | You want to see where deterministic and cloud generation plug in. |
| [app/providers/aws_bedrock.py](app/providers/aws_bedrock.py) | Optional Amazon Web Services Bedrock grounded answer generator. | You want to see Bedrock Converse after retrieval. |
| [app/providers/oci_generative_ai.py](app/providers/oci_generative_ai.py) | Optional Oracle Cloud Infrastructure Generative AI grounded answer generator. | You want to compare Oracle Cloud Infrastructure chat objects with Bedrock dictionaries. |
| [tests/test_enterprise_rag.py](tests/test_enterprise_rag.py) | Behavior scenarios. | You want executable examples. |

## First Reading Pass

Read these in order:

1. [app/schemas.py](app/schemas.py): `Document`, `Chunk`, `QueryRequest`, `RagAnswer`
2. [app/chunking.py](app/chunking.py): `chunk_document()`
3. [app/retrieval.py](app/retrieval.py): `InMemoryRagIndex.ingest()` and `search()`
4. [app/service.py](app/service.py): `EnterpriseRagService.answer()`
5. [app/generation.py](app/generation.py): `ExtractiveAnswerGenerator.generate()`
6. [app/providers/aws_bedrock.py](app/providers/aws_bedrock.py): `AwsBedrockRagAnswerGenerator.generate()`
7. [app/providers/oci_generative_ai.py](app/providers/oci_generative_ai.py): `OciGenerativeAiRagAnswerGenerator.generate()`
8. [tests/test_enterprise_rag.py](tests/test_enterprise_rag.py): each scenario test

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `EnterpriseRagService.ingest()` | Hands documents to the index. | Ingestion is separate from query serving. |
| 02 | `InMemoryRagIndex.ingest()` | Calls `chunk_document()` for every document. | Retrieval operates on chunks, not whole documents. |
| 03-04 | `chunk_document()` | Sentence-like chunks with Access Control List groups, metadata, freshness, source Uniform Resource Identifier, and tokens. | Source controls travel with each chunk. |
| 05 | `EnterpriseRagService.answer()` | Main query method. | This is the runtime answer path. |
| 06-08 | `InMemoryRagIndex.search()` | Token overlap, metadata filters, Access Control List filters, score/freshness sorting. | Enterprise retrieval must enforce permissions before answering. |
| 09a-10a | no-hit branch in `answer()` | Returns `status = no_answer`. | No accessible source is different from hallucinating an answer. |
| 09b | `_conflicting_refund_windows()` | Detects inconsistent refund-window facts. | Conflicting sources should route to review. |
| 10c/10d | `_citation()` | Converts hits into citation objects. | Answers include evidence, not only text. |
| 11c-12c | conflict branch in `answer()` | Returns `status = needs_review`. | The system exposes uncertainty instead of hiding it. |
| 11d-12d | answered branch in `answer()` | Calls the answer generator with hits and citations. | The simplest path stays deterministic while cloud generators can be injected. |

## Scenario Walkthroughs

### Permission Filtering

Documents:

```text
Public Support -> groups ["support"]
Legal Memo -> groups ["legal"]
```

Query user has:

```text
groups ["support"]
```

Expected result:

- only the support document is cited
- legal chunk is counted in `denied_chunk_count`
- status is `answered`

Test: `test_permission_filtering_hides_restricted_chunks`

### Citation-Backed Answer

Expected result:

- answer includes source-derived text
- citation includes `doc_id`, `chunk_id`, title, source Uniform Resource Identifier, timestamp, and quote

Test: `test_answer_includes_citations`

### Metadata Filtering

Query uses:

```python
filters={"department": "finance"}
```

Expected result:

- only chunks with matching metadata are considered
- Access Control List filtering still applies after metadata filtering

Test: `test_metadata_filtering_limits_retrieval_scope`

### Conflict Handling

Sources say:

```text
refund window is 30 days
refund window is 45 days
```

Expected result:

- status is `needs_review`
- `conflict_detected = true`
- citations include both conflicting sources

Test: `test_conflicting_sources_route_to_review`

### Freshness Tie-Breaking

Two chunks have similar scores but different `updated_at` values.

Expected result:

- newer chunk ranks first
- answer is based on newer source

Test: `test_freshness_breaks_score_ties`

## What to Search For

```text
Sequence 06
denied_chunk_count
acl_groups: Access Control List groups attached to documents and chunks
filters
updated_at
needs_review
conflict_detected
refund window is
```

## Learning Exercises

1. Add a new metadata field such as `region` and query with `filters={"region": "us"}`.
2. Add a document with multiple sentences and inspect the generated chunk IDs.
3. Add a query group that can access both support and legal chunks.
4. Change `top_k` and inspect citation ordering.
5. Add a new conflict detector for another fact pattern.
