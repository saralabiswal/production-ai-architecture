# BP-03 Design a Document Q&A System for Enterprise Use

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

## Metadata

| Field | Value |
| --- | --- |
| ID | BP-03 |
| Area | RAG |
| Difficulty | Medium |
| Source | `T07a_Technical_Architecture_Blueprints_All15.html` |
| Status | Draft |

## Executive Summary

An enterprise document question answering system lets employees ask natural language questions over company knowledge while preserving source permissions, document freshness, citations, and auditability.

The production challenge is not just retrieving the most relevant text. Enterprise documents have owners, versions, Access Control Lists, classifications, retention policies, and stale or conflicting facts. A safe system retrieves only allowed evidence, answers only from cited sources, routes stale or conflicting evidence to review, and returns no answer when no accessible source supports the question.

## Problem Definition

The system must accept a user question, resolve trusted enterprise identity, retrieve relevant source chunks, enforce document permissions, preserve citations, compose a grounded answer, and produce audit evidence.

The design must handle:

- document ingestion from multiple enterprise repositories
- source permissions and classification
- tenant and user isolation
- metadata filters such as department, product, region, and document type
- source freshness and versioning
- conflicting facts across documents
- citation-backed answers
- no-answer behavior when evidence is missing or restricted
- retry safety through idempotency
- audit, evaluation, and operational monitoring

## Core Requirements

### Functional Requirements

- Ingest documents with document ID, title, source Uniform Resource Identifier, updated timestamp, classification, metadata, and Access Control List groups.
- Chunk documents while preserving source controls on every chunk.
- Accept questions with trusted user and tenant context.
- Apply request policy before retrieval.
- Retrieve candidate chunks by query relevance and metadata filters.
- Enforce Access Control List groups and classification clearance before answer generation.
- Count denied matching evidence without exposing restricted content.
- Return citations for every answered response.
- Route stale evidence and conflicting evidence to review.
- Return `no_answer` when no accessible source supports the question.
- Store terminal responses by idempotency key.
- Write audit events for terminal decisions.

### Non-Functional Requirements

- Authorization must be deterministic and query-time enforced.
- The model or answer composer must not decide whether restricted evidence is visible.
- Citations must be reproducible through document IDs, chunk IDs, source URIs, and versions.
- Retrieval and answer latency must fit interactive use.
- Indexing lag, permission-sync lag, and audit failures must be observable.
- Evaluation must include permission and no-answer correctness, not only answer quality.

## Logical Architecture

[Logical architecture diagram](../diagrams/enterprise-document-qa/logical.md)

```text
Enterprise user
-> Document Q&A API
-> Idempotency check
-> Request policy
-> Retrieval
-> Metadata filters
-> Access Control List and classification checks
-> Allowed evidence and denied evidence count
-> Citations
-> Freshness check
-> Conflict check
-> Grounded answer / no_answer / needs_review
-> Audit
```

Key principle:

> The answer composer only sees allowed evidence. Authorization, freshness, conflicts, no-answer behavior, and audit are service responsibilities.

## Technical Architecture

[Physical architecture diagram](../diagrams/enterprise-document-qa/physical.md)

| Component | Responsibility |
| --- | --- |
| Document Q&A API | Accept question, identity context, filters, and idempotency key |
| Identity Provider | Resolve tenant, user, groups, roles, and classification clearance |
| Request Policy | Reject malformed, unsafe, or unsupported requests before retrieval |
| Ingestion Pipeline | Extract text, sections, tables, metadata, permissions, and versions |
| Chunker | Split source documents while preserving permissions and source metadata |
| Search Index | Retrieve candidate chunks using keyword, vector, or hybrid search |
| Metadata Filter | Limit retrieval by department, product, region, owner, or document type |
| Authorization Filter | Enforce Access Control List groups and classification clearance |
| Evidence Validator | Check freshness, conflicts, and minimum evidence requirements |
| Answer Composer | Compose answer only from allowed cited evidence |
| Review Queue | Receive stale, conflicting, or uncertain answers |
| Audit Store | Record request, filters, chunk IDs, denied counts, status, and reason codes |
| Evaluation System | Measure groundedness, citation precision, no-answer quality, and access enforcement |

## Runtime Flow

[Runtime sequence diagram](../diagrams/enterprise-document-qa/runtime-sequence.md)

1. User submits a question with tenant, user, filters, and idempotency metadata.
2. The service checks whether the idempotency key already has a terminal result.
3. Request policy blocks malformed or unsafe questions.
4. Retrieval searches document chunks using the question and metadata filters.
5. Query-time authorization removes chunks the user cannot read.
6. Matching denied chunks are counted but not exposed.
7. If no accessible evidence remains, the service returns `no_answer`.
8. Citations are built from allowed chunks.
9. Evidence freshness is checked against source thresholds.
10. Conflicting facts are detected where possible.
11. Stale or conflicting evidence returns `needs_review`.
12. Answer composer builds an answer from allowed cited evidence.
13. Terminal result is stored by idempotency key.
14. Audit event is written.
15. Stable response is returned.

## Data Model

### Source Document

```json
{
  "doc_id": "it_reset",
  "title": "IT Password Reset Policy",
  "body": "Password reset requires manager approval.",
  "acl_groups": ["employees"],
  "source_uri": "sharepoint://it/reset",
  "updated_at": 20240601,
  "classification": "internal",
  "metadata": {
    "department": "it"
  }
}
```

### Question Request

```json
{
  "request_id": "req_123",
  "question": "How does password reset approval work?",
  "user": {
    "tenant_id": "tnt_acme",
    "user_id": "usr_1",
    "groups": ["employees"],
    "allowed_classifications": ["public", "internal"]
  },
  "idempotency_key": "idem_123",
  "filters": {
    "department": "it"
  },
  "top_k": 3,
  "min_updated_at": 20240101
}
```

### Response Statuses

| Status | Meaning |
| --- | --- |
| `answered` | Accessible evidence supported an answer |
| `no_answer` | No accessible evidence supported the question |
| `needs_review` | Evidence was stale, conflicting, or otherwise unsafe to answer automatically |
| `policy_denied` | Request policy blocked the question before retrieval |

### Citation

```json
{
  "doc_id": "it_reset",
  "chunk_id": "it_reset#chunk-1",
  "title": "IT Password Reset Policy",
  "source_uri": "sharepoint://it/reset",
  "updated_at": 20240601,
  "quote": "Password reset requires manager approval."
}
```

## API and Event Contracts

### Request Contract

```http
POST /v1/document-qa/answer
Authorization: Bearer <token>
Idempotency-Key: idem_123
Content-Type: application/json
```

```json
{
  "question": "What is the travel reimbursement approval rule?",
  "filters": {
    "department": "finance"
  },
  "top_k": 3,
  "min_updated_at": 20240101
}
```

### Audit Event

```json
{
  "request_id": "req_123",
  "tenant_id": "tnt_acme",
  "user_id": "usr_1",
  "status": "answered",
  "reason_codes": [],
  "retrieved_chunk_ids": ["it_reset#chunk-1"],
  "denied_chunk_count": 0
}
```

## Failure Handling

- Duplicate idempotency keys return the original terminal result.
- Empty, malformed, or secret-like questions are denied before retrieval.
- No accessible source returns `no_answer`.
- Matching restricted sources are counted but not exposed.
- Stale evidence returns `needs_review`.
- Conflicting evidence returns `needs_review`.
- Search index failure should return a typed degraded or retryable status.
- Audit write failure should alert operations and avoid silent success.
- Permission-sync lag should fail closed for restricted documents.

## Security, Privacy, and Policy

Enterprise document Q&A often handles sensitive internal knowledge. Production policy should include:

- trusted identity and group resolution
- tenant isolation
- Access Control List group enforcement
- classification clearance enforcement
- metadata-filter validation
- query and response redaction
- document owner approval for sensitive sources
- no-answer behavior for unsupported or restricted questions
- immutable audit events
- retention and deletion controls

The system should never rely on the model to decide whether a restricted document can be shown.

## Observability

Track:

- request status
- reason codes
- retrieval latency
- answer latency
- retrieved chunk IDs
- denied chunk count
- source freshness
- no-answer rate
- needs-review rate
- conflict rate
- citation count and citation precision
- permission-filter outcomes
- trace ID across API, retrieval, composer, and audit

## Evaluation

Maintain golden question sets by department, document type, and access tier:

- answerable public/internal questions
- restricted questions that should not leak content
- no-answer questions
- stale-policy questions
- conflicting-source questions
- metadata-filter questions
- adversarial extraction attempts

Measure:

- grounded answer quality
- citation precision
- citation recall
- no-answer correctness
- permission enforcement
- stale-evidence routing
- conflict routing
- latency by source count and top-k

## Capacity and Scaling

Scaling concerns include:

- document ingestion throughput
- chunk volume
- embedding or indexing cost
- query concurrency
- authorization-filter cost
- cache hit rate
- citation lookup latency
- audit storage volume
- re-indexing after permission changes

Common production optimizations:

- partition indexes by tenant or source class
- pre-filter by metadata before vector search where supported
- cache authorized retrieval results for low-risk, low-change sources
- use incremental indexing for changed documents
- keep hot policy and permission metadata close to retrieval

## Runnable Lab

The runnable lab is:

[Enterprise Document Q&A Lab](../../examples/enterprise-rag/labs/bp-03-enterprise-document-qa/)

It demonstrates the core control path with deterministic code and tests:

- Access Control List and classification filtering
- citation-backed answer
- denied evidence count
- metadata filters
- stale-evidence review
- conflict review
- no-answer behavior
- idempotent replay

## Related Patterns and Examples

- [RAG Systems Pattern](../patterns/rag-systems.md)
- [Multi-Tenancy Pattern](../patterns/multi-tenancy.md)
- [Enterprise RAG Example](../../examples/enterprise-rag/)
- [Enterprise Document Q&A Diagrams](../diagrams/enterprise-document-qa/)
