# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP (minimum viable product) demonstrates the control flow of enterprise Retrieval-Augmented Generation. A production system needs stronger ingestion, indexing, permission, quality, and operations design.

Reference code sketch: [production_reference.py](production_reference.py)

## Ingestion

- Track source system, document owner, version, freshness, deletion state, and data classification.
- Make ingestion idempotent and resumable.
- Add extraction pipelines for Portable Document Format files, Office files, HyperText Markup Language files, images, and tables.
- Preserve source offsets so citations can link to exact document spans.

## Chunking and Embeddings

- Tune chunking by document type and task.
- Store chunk text, normalized text, metadata, source offsets, and embedding model version.
- Re-embed when source content, chunking strategy, or embedding model changes.
- Add hybrid retrieval with lexical, vector, metadata, and reranking stages.

## Permissions

- Enforce Access Control Lists at retrieval time, not only during ingestion.
- Sync group membership from the enterprise identity provider.
- Include document-level and row-level permissions where needed.
- Test permission boundaries with adversarial queries.

## Answer Generation

- Require citation-backed answers for enterprise knowledge tasks.
- Detect conflicts, stale sources, missing citations, and unsupported claims.
- Route high-impact answers to human review.
- Separate retrieval confidence from generation confidence.

## Evaluation

- Maintain golden queries with expected sources and answer requirements.
- Track recall, precision, citation accuracy, groundedness, permission leaks, and freshness.
- Run regression tests before changing chunking, embeddings, retrievers, or prompts.

## Operations

- Monitor ingestion lag, index freshness, retrieval latency, empty-answer rate, conflict rate, and citation accuracy.
- Support source deletion and right-to-be-forgotten workflows.
- Encrypt indexes and logs that contain enterprise text.
