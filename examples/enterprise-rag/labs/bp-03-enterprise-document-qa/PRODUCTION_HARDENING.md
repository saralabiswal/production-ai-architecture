# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates the control flow for enterprise document question answering. A production system needs stronger controls around ingestion, identity, authorization, freshness, citations, evaluation, audit, and operations.

Reference code sketch: [production_reference.py](production_reference.py)

## Identity and Authorization

- Resolve user groups from an enterprise identity provider, not from request text.
- Use tenant, user, group, role, clearance, and purpose-of-use context in every retrieval request.
- Enforce both Access Control List group checks and document classification checks.
- Re-check authorization at query time because document permissions change.

## Ingestion and Indexing

- Ingest from approved enterprise repositories such as content management systems, file stores, ticket systems, and policy systems.
- Preserve document ID, version, source Uniform Resource Identifier, owner, classification, retention policy, and permission metadata.
- Chunk documents with section headings, page numbers, table boundaries, and token limits.
- Delete or re-index chunks when source permissions or document versions change.

## Retrieval

- Use hybrid retrieval where appropriate: keyword search, vector search, metadata filters, and source ranking.
- Apply metadata and authorization filters before answer generation.
- Track denied evidence counts without exposing denied source content.
- Prefer newer authoritative sources when scores tie.

## Answer Generation

- Require citations for every factual answer.
- Instruct any Large Language Model adapter to answer only from supplied evidence.
- Route no-evidence, stale-evidence, or conflicting-evidence cases to no-answer or review.
- Do not let the model decide whether restricted evidence can be shown.

## Freshness and Conflict Handling

- Define freshness thresholds by document type.
- Detect conflicting claims and route them to source owners or reviewers.
- Prefer authoritative source classes, such as active policy documents over archived notes.
- Keep stale and conflict reason codes stable for reporting.

## Audit and Compliance

- Store immutable audit events for request, identity, filters, retrieved chunk IDs, denied counts, status, reason codes, and trace ID.
- Avoid storing full sensitive source text in audit when a hash or chunk ID is enough.
- Make citations reproducible by preserving document versions.
- Support legal hold, retention, deletion, and export requirements.

## Evaluation

- Maintain golden question sets by department, permission tier, and document type.
- Evaluate answer groundedness, citation precision, no-answer correctness, permission enforcement, freshness routing, and conflict routing.
- Include adversarial questions that try to extract restricted source content.
- Review false no-answer and false answer cases separately.

## Operations

- Monitor no-answer rate, denied-evidence rate, stale-evidence rate, conflict rate, retrieval latency, and answer latency.
- Alert on permission-sync failures, indexing lag, citation failures, and audit write failures.
- Provide a source-owner workflow for stale or conflicting documents.
- Keep runbooks for re-indexing, permission rollback, and document takedown.
