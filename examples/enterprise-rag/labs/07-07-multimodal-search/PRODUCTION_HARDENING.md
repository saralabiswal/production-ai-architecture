# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates the control flow for multi-modal search. A production system needs stronger controls around media ingestion, extraction, embeddings, vector indexes, access control, reranking, quality evaluation, latency, audit, and feedback loops.

Reference code sketch: [production_reference.py](production_reference.py)

## Media Ingestion

- Extract text from documents, images, slides, and Portable Document Format files.
- Run optical character recognition for screenshots and scanned images.
- Generate audio and video transcripts.
- Extract key frames, thumbnails, captions, detected objects, and visual labels.
- Store source lineage for every extracted signal.

## Embeddings and Indexes

- Use separate embedding models or vector spaces for text, image, audio transcript, and video frame signals when needed.
- Version every embedding model and extraction pipeline.
- Keep tenant, repository, classification, and Access Control List metadata in the index.
- Reindex assets when extraction models, permission metadata, or source content changes.
- Support hybrid retrieval: lexical search plus vector search.

## Access Control

- Enforce user groups and classification before returning any result.
- Count denied matches for operational visibility without leaking titles, snippets, thumbnails, or source locations.
- Keep permission metadata synchronized with source systems.
- Fail closed when permissions cannot be verified.

## Ranking and Reranking

- Use bounded candidate recall before expensive reranking.
- Rerank across modalities using query intent, field contribution, freshness, and source quality.
- Keep business rules and compliance exclusions outside the model.
- Track ranker version and score components for debugging.

## Latency and Availability

- Define stage budgets for query parsing, candidate retrieval, access filtering, reranking, and audit.
- Use cached popular or recent results for degraded serving when indexes are unavailable.
- Avoid media extraction in the synchronous search request path.
- Monitor p50, p95, and p99 latency by modality and repository.

## Quality Evaluation

- Build labeled datasets for text, image, audio, and video search tasks.
- Measure recall, precision, normalized discounted cumulative gain, zero-result rate, and denied-result rate.
- Evaluate cross-modal cases such as text query to image result and text query to video transcript result.
- Track regressions by repository, modality, language, and classification level.

## Audit and Feedback

- Log request ID, user, tenant, query hash, filters, modalities, returned asset IDs, reason codes, and denied counts.
- Capture clicks, opens, saves, hides, refinements, and zero-result follow-up queries.
- Avoid logging raw sensitive query text when policy requires minimization.
- Feed user interactions back into ranking evaluation and offline training.
