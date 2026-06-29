# Conflicting-source RAG Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [ConflictingSourceRagService.answer()](app/service.py) and [test_conflicting_source_rag.py](tests/test_conflicting_source_rag.py).

## Mental Model

Conflict-aware RAG is evidence handling, not answer forcing.

```text
Question
  -> access check
  -> retrieve evidence
  -> extract claims
  -> group claims
  -> detect conflict
  -> answer, no-answer, or needs-review
  -> audit
```

When evidence disagrees, the system should preserve the disagreement and ask for review instead of hiding it behind a confident answer.

## Main Gates

1. **Idempotency gate**: duplicate keys return the same answer or review result.
2. **Access gate**: users only retrieve documents from their groups.
3. **Retrieval gate**: source documents match question terms.
4. **Claim gate**: evidence is reduced to comparable claims.
5. **Conflict gate**: multiple distinct claims produce `needs_review`.
6. **No-answer gate**: no evidence returns `no_answer`.
7. **Audit gate**: citations and conflict reasons are recorded.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main control flow |
| `retrieval.py` | Permission-aware evidence retrieval |
| `conflicts.py` | Claim grouping and conflict detection |
| `answer.py` | Answer/no-answer/review text |
| `corpus.py` | Source documents |
| `audit.py` | Evidence record |

## Learning Exercises

1. Add source authority weighting.
2. Add claim-level confidence.
3. Add recency-aware conflict resolution for low-risk cases.
4. Add reviewer resolution feedback.
5. Add conflict metrics by source system.
