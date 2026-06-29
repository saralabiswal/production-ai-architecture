# BP-25 Design a RAG System That Handles Conflicting Information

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
| ID | BP-25 |
| Area | RAG |
| Difficulty | Hard |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

A RAG system that handles conflicting information must preserve disagreement instead of forcing a single confident answer. When retrieved sources disagree, the system should identify the conflicting claims, cite the sources, and route the case to review when automatic resolution is unsafe.

Core principle:

> Conflicting evidence is a first-class outcome, not an answer-generation inconvenience.

## Core Requirements

- Retrieve only sources the user is authorized to access.
- Extract comparable claims from retrieved evidence.
- Group claims by normalized value.
- Detect when sources disagree.
- Return `needs_review` for unresolved conflicts.
- Return `no_answer` when no evidence is available.
- Cite source document IDs in all evidence-backed responses.
- Audit citations, claims, conflict reason codes, and terminal status.
- Replay duplicate requests without duplicate audit writes.

## Logical Architecture

[Logical architecture diagram](../diagrams/conflicting-source-rag/logical.md)

```text
Question
  -> Access gate
  -> Evidence retrieval
  -> Claim extraction
  -> Conflict detection
  -> Answer or review text
  -> Audit
  -> RAG response
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/conflicting-source-rag/runtime-sequence.md)

1. User asks a question.
2. Service checks idempotency key.
3. Retriever returns accessible evidence only.
4. Claim extractor normalizes evidence into comparable claims.
5. Conflict detector groups claims and detects disagreement.
6. Composer answers only when claims agree.
7. Conflicts return `needs_review`.
8. Audit records citations and reason codes.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Missing access groups | Return `policy_denied` |
| No accessible evidence | Return `no_answer` |
| Claims conflict | Return `needs_review` |
| Claims agree | Return `answered` with citations |
| Duplicate request | Return prior response without duplicate audit |

## Security and Governance

- Preserve access control during retrieval and review.
- Keep source authority and recency rules versioned.
- Avoid silently choosing one source when policy requires review.
- Track reviewer resolutions and feed corrections to source owners.
- Audit source IDs, claim groups, conflict decisions, and final answer text.

## Reference Implementation Shape

The runnable reference lab lives in [examples/enterprise-rag/labs/bp-25-conflicting-source-rag](../../examples/enterprise-rag/labs/bp-25-conflicting-source-rag/).

```text
examples/enterprise-rag/labs/bp-25-conflicting-source-rag/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    corpus.py
    text.py
    retrieval.py
    conflicts.py
    answer.py
    audit.py
  tests/
    test_conflicting_source_rag.py
```

## Related Material

- [Conflicting-source RAG Lab](../../examples/enterprise-rag/labs/bp-25-conflicting-source-rag/)
- [Conflicting-source RAG Diagram Package](../diagrams/conflicting-source-rag/)
- [Enterprise RAG Example](../../examples/enterprise-rag/)
