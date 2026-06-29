# BP-07 Design a Multi-modal Search System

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
| ID | BP-07 |
| Area | RAG |
| Difficulty | Hard |
| Source | `T07a_Technical_Architecture_Blueprints_All15.html` |
| Status | Draft |

## Executive Summary

A multi-modal search system lets users retrieve relevant information across text, images, audio, video, scanned documents, and metadata using one search experience.

The production challenge is not just building embeddings. The system must extract searchable signals from each media type, preserve source lineage, enforce permissions, support hybrid lexical and vector retrieval, fuse scores across modalities, rerank candidates, and return explainable results without leaking restricted content.

Core principle:

> Multi-modal search is an evidence retrieval system. Extraction, indexing, permission filtering, rank fusion, and audit matter as much as the embedding model.

## Problem Definition

The system must answer a user's search intent across repositories that contain documents, screenshots, slide decks, product images, audio recordings, video meetings, and other media.

The design must handle:

- text extraction from documents and web pages
- Optical Character Recognition from screenshots and scanned documents
- audio and video transcription
- visual labels, captions, detected objects, and key frames
- multiple embedding spaces or modality-specific indexes
- hybrid retrieval across lexical and vector search
- access control across source repositories
- classification and tenant isolation
- cross-modal reranking
- result snippets and source links
- feedback events for search quality improvement

## Core Requirements

### Functional Requirements

- Ingest text, image, audio, and video assets with source URI, metadata, classification, and Access Control List groups.
- Extract searchable signals from each modality.
- Generate lexical tokens and semantic embeddings for supported fields.
- Accept user queries with modality filters, metadata filters, top-k, idempotency key, and user context.
- Retrieve bounded candidates from lexical and vector indexes.
- Enforce access control before returning result details.
- Fuse scores across title, body text, image labels, Optical Character Recognition text, transcript, metadata, and embeddings.
- Return ranked results with matched fields, snippets, reason codes, source URI, and score.
- Count denied matching results without exposing restricted content.
- Write audit events for answered, denied, empty, and replayed searches.

### Non-Functional Requirements

- Keep media extraction and embedding generation out of the synchronous query path.
- Keep search latency predictable by bounding candidate recall and reranking.
- Enforce tenant, repository, group, and classification boundaries before response shaping.
- Version extraction pipelines, embedding models, index schemas, and rerankers.
- Support reindexing when content, permissions, or models change.
- Track quality by modality, repository, language, and query type.
- Avoid logging raw sensitive query text when policy requires minimization.

## Logical Architecture

[Logical architecture diagram](../diagrams/multimodal-search/logical.md)

```text
Search user interface
  -> Multi-modal search service
  -> Idempotency check
  -> Request policy
  -> Modality and metadata narrowing
  -> Lexical and vector retrieval
  -> Access control and classification checks
  -> Rank fusion and reranking
  -> Result shaping
  -> Audit
  -> Stable response
```

Ingestion runs separately:

```text
Source repositories
  -> media extraction pipeline
  -> text, labels, Optical Character Recognition, transcript, metadata
  -> embedding generation
  -> lexical and vector indexes
```

## Technical Architecture

[Physical architecture diagram](../diagrams/multimodal-search/physical.md)

| Component | Responsibility |
| --- | --- |
| Search UI | Sends query, modality filters, metadata filters, and user context |
| Search API | Validates request shape, authentication, authorization, and limits |
| Media Extraction Pipeline | Extracts text, visual labels, Optical Character Recognition text, captions, transcripts, and metadata |
| Embedding Jobs | Creates modality-specific vectors and records model versions |
| Lexical Index | Supports exact terms, filters, source metadata, and keyword search |
| Vector Index | Supports semantic retrieval by modality or unified embedding space |
| Permission Service | Verifies Access Control List groups, repository permissions, tenant, and classification |
| Cross-modal Reranker | Reorders candidates using query intent and multi-modal evidence |
| Result Shaper | Produces snippets, thumbnails, matched fields, reason codes, and source links |
| Audit Store | Records returned IDs, denied counts, query hash, model versions, and trace ID |
| Feedback Stream | Captures clicks, opens, hides, refinements, and zero-result follow-ups |
| Evaluation Pipeline | Measures recall, precision, ranking quality, and regressions |

## Runtime Flow

[Runtime sequence diagram](../diagrams/multimodal-search/runtime-sequence.md)

1. Client submits a query with requested modalities, filters, top-k, and idempotency key.
2. Service checks whether the idempotency key already has a stored response.
3. Request policy validates non-empty query text, supported modalities, and top-k limits.
4. Search layer applies modality and metadata narrowing.
5. Lexical and vector retrieval produce bounded candidate sets.
6. Scoring computes field-level and modality-level relevance.
7. Permission service removes candidates the user cannot access.
8. Reranker fuses evidence across modalities and sorts accessible candidates.
9. If no accessible result remains, service returns `no_results`.
10. Result shaper returns hits with snippets, matched fields, reason codes, and source URI.
11. Audit event records terminal search evidence.
12. Response is stored for idempotent replay.

## Data Model

### Search Asset

```json
{
  "asset_id": "img_gateway_diagram",
  "title": "Architecture Diagram",
  "modality": "image",
  "source_uri": "s3://docs/gateway-diagram.png",
  "updated_at": 20240601,
  "acl_groups": ["employees"],
  "classification": "internal",
  "visual_labels": ["gateway", "control plane", "routing"],
  "ocr_text": "AI gateway control plane routes model requests.",
  "metadata": {
    "department": "platform"
  }
}
```

### Search Query

```json
{
  "request_id": "req_123",
  "query": "gateway control plane",
  "modalities": ["image", "video"],
  "filters": {
    "department": "platform"
  },
  "top_k": 5,
  "idempotency_key": "idem_123"
}
```

### Search Hit

```json
{
  "asset_id": "img_gateway_diagram",
  "title": "Architecture Diagram",
  "modality": "image",
  "source_uri": "s3://docs/gateway-diagram.png",
  "score": 12.0,
  "matched_fields": ["visual_labels", "ocr_text"],
  "reason_codes": ["visual_match", "ocr_match"],
  "snippet": "AI gateway control plane routes model requests."
}
```

## API and Event Contracts

### Search API

```http
POST /v1/search/multimodal
Authorization: Bearer <token>
Idempotency-Key: idem_123
Content-Type: application/json
```

```json
{
  "query": "refund window",
  "modalities": ["text", "audio"],
  "filters": {
    "department": "support"
  },
  "top_k": 10
}
```

### Audit Event

```json
{
  "request_id": "req_123",
  "tenant_id": "tnt_acme",
  "user_id": "usr_1",
  "status": "answered",
  "returned_asset_ids": ["audio_refund"],
  "reason_codes": [],
  "denied_asset_count": 1
}
```

### Feedback Event

```json
{
  "event_type": "search_result_opened",
  "request_id": "req_123",
  "asset_id": "audio_refund",
  "position": 1,
  "modality": "audio"
}
```

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Duplicate idempotency key | Return stored response and mark it as replayed |
| Unsupported modality | Return `policy_denied` before index work |
| Extraction pipeline failure | Mark asset extraction as failed and retry asynchronously |
| Embedding generation failure | Keep lexical search available when possible |
| Vector index timeout | Return lexical results or degraded response if policy allows |
| Permission service unavailable | Fail closed for protected repositories |
| No accessible result | Return `no_results` with denied count when safe |
| Audit write failure | Alert operations and avoid silently losing search evidence |

## Security, Privacy, and Policy

Production controls should include:

- tenant and repository isolation
- Access Control List synchronization with source systems
- classification checks before result shaping
- query logging minimization
- secure thumbnail and preview generation
- source URI authorization before redirecting users
- permission-aware cached results
- denied-result counting without content leakage
- versioned extraction, embedding, and ranking policies

## Observability

Track:

- query volume by modality and repository
- zero-result rate
- denied-result rate
- candidate count before and after access filtering
- lexical retrieval latency
- vector retrieval latency
- reranking latency
- extraction backlog and failure rate
- embedding freshness
- click-through and result-open rate
- hide or complaint rate
- evaluation metrics by modality and language

## Reference Implementation Shape

The runnable reference lab lives in [examples/enterprise-rag/labs/bp-07-multimodal-search](../../examples/enterprise-rag/labs/bp-07-multimodal-search/).

```text
examples/enterprise-rag/labs/bp-07-multimodal-search/
  README.md                 quick start, behavior examples, run/test commands
  IMPLEMENTATION_GUIDE.md   code navigation path and calling sequence
  PRODUCTION_HARDENING.md   production options and trade-offs
  production_reference.py   commented production contracts
  app/
    service.py              search orchestration and control gates
    schemas.py              user, asset, query, hit, response, audit dataclasses
    index.py                in-memory multi-modal index
    scoring.py              tokenization and deterministic score fusion
    policy.py               query validation, filters, and access checks
    audit.py                in-memory terminal audit events
  tests/
    test_multimodal_search.py
```

Recommended code reading path:

1. `tests/test_multimodal_search.py`: read behavior expectations first.
2. `app/schemas.py`: understand asset and query contracts.
3. `app/service.py`: read `MultiModalSearchService.search()` from top to bottom.
4. `app/index.py`: inspect modality, metadata, scoring, access, and rank ordering.
5. `app/scoring.py`: see how extracted fields contribute to score fusion.
6. `app/policy.py`: review request and access-control boundaries.
7. `app/audit.py`: see terminal decision evidence.

## Design Trade-Offs

| Decision | Option A | Option B | Recommendation |
| --- | --- | --- | --- |
| Embedding space | One unified embedding model | Separate modality-specific embeddings | Start hybrid; validate quality by modality |
| Retrieval | Vector search only | Hybrid lexical plus vector | Use hybrid retrieval for enterprise content |
| Permissions | Filter after result shaping | Filter before returning details | Filter before shaping or snippets |
| Extraction | Synchronous at query time | Asynchronous ingestion pipeline | Extract before serving queries |
| Reranking | Rerank everything | Rerank bounded candidates | Bound candidates before expensive reranking |
| Denied matches | Hide entirely | Count without leaking content | Count denied matches for operations only |

## Production Hardening Checklist

- Extraction pipeline is idempotent and retryable.
- Embedding model versions are stored with every indexed record.
- Access metadata is synchronized from source systems.
- Vector and lexical indexes support tenant and classification filters.
- Reranker has latency budgets and fallback behavior.
- Snippets and thumbnails are permission-aware.
- Feedback events are captured for evaluation.
- Quality dashboards separate text, image, audio, and video behavior.
- Reindexing is supported after model, permission, or source changes.

## Related Material

- [Multi-modal Search Lab](../../examples/enterprise-rag/labs/bp-07-multimodal-search/)
- [Multi-modal Search Diagram Package](../diagrams/multimodal-search/)
- [Enterprise RAG Example](../../examples/enterprise-rag/)
