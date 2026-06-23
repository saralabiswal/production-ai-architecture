# Enterprise Document Q&A Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the Enterprise Document Q&A lab as an implementation, not just as a runnable demo.

Use it with:

- [README.md](README.md) for quick start and behavior examples
- [Code Calling Sequence](../../../../docs/diagrams/enterprise-document-qa/code-calling-sequence.md) for the numbered runtime flow
- [EnterpriseDocumentQaService.answer()](app/service.py) as the main code path
- [test_enterprise_document_qa.py](tests/test_enterprise_document_qa.py) as executable proof of behavior

## How to Use This Guide

Do not read the files alphabetically. Read the request path first, then inspect the helper modules that support each gate.

Recommended setup:

1. Open this guide.
2. Open [docs/diagrams/enterprise-document-qa/code-calling-sequence.md](../../../../docs/diagrams/enterprise-document-qa/code-calling-sequence.md).
3. Open [app/service.py](app/service.py).
4. Search the code for `Sequence 01`, `Gate 0`, `Gate 1`, and so on.
5. After each section, run or inspect the matching test in [tests/test_enterprise_document_qa.py](tests/test_enterprise_document_qa.py).

The comments in the code use this format:

```text
Sequence XX: maps code to the code-calling sequence diagram.
Purpose: explains why the method exists.
Gate N: marks an important document Q&A control decision.
```

## Mental Model

Enterprise document question answering is Retrieval-Augmented Generation with stronger enterprise controls.

Retrieval-Augmented Generation means the system retrieves trusted source evidence before composing an answer. In enterprise document Q&A, retrieval is not enough. The service must also enforce source permissions, document classification, metadata filters, freshness, conflict handling, citations, no-answer behavior, and audit.

Main idea:

```text
Document question
  -> idempotency check
  -> request policy
  -> retrieval with metadata filters
  -> Access Control List and classification checks
  -> citation creation
  -> freshness check
  -> conflict check
  -> answer / no_answer / needs_review
  -> audit event
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [tests/test_enterprise_document_qa.py](tests/test_enterprise_document_qa.py) | Executable enterprise Q&A scenarios | You want the fastest behavior overview. |
| [app/schemas.py](app/schemas.py) | Document, user, request, citation, answer, and audit contracts | You want to understand the data moving through the workflow. |
| [app/service.py](app/service.py) | Main orchestrator | You want the architecture in executable form. |
| [app/policy.py](app/policy.py) | Request policy | You want the pre-retrieval safety boundary. |
| [app/chunking.py](app/chunking.py) | Tokenization and document chunking | You want to see how document controls travel with text. |
| [app/retrieval.py](app/retrieval.py) | Metadata, permission, classification, score, and freshness retrieval | You want the source-access rules. |
| [app/evidence.py](app/evidence.py) | Freshness and conflict checks | You want review routing logic. |
| [app/generation.py](app/generation.py) | Extractive answer composer | You want the answer boundary after controls pass. |
| [app/audit.py](app/audit.py) | Audit event collector | You want terminal decision evidence. |

## First Reading Pass

Read these methods in order:

1. [tests/test_enterprise_document_qa.py](tests/test_enterprise_document_qa.py): scenario setup and expected outcomes
2. [app/schemas.py](app/schemas.py): `EnterpriseDocument`, `DocumentQuestion`, and `DocumentAnswer`
3. [app/service.py](app/service.py): `EnterpriseDocumentQaService.answer()`
4. [app/policy.py](app/policy.py): `evaluate_question()`
5. [app/retrieval.py](app/retrieval.py): `EnterpriseDocumentIndex.search()`
6. [app/evidence.py](app/evidence.py): `stale_chunk_ids()` and `conflicting_refund_windows()`
7. [app/generation.py](app/generation.py): `ExtractiveAnswerComposer.compose()`
8. [app/audit.py](app/audit.py): `AuditLog.write()`

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `DocumentQuestion(...)` in tests | Builds the typed question and user context. | Tests show the external contract first. |
| 02-04 | `ingest()` and `chunk_document()` | Source documents become controlled chunks. | Permissions and source metadata must travel with each chunk. |
| 05 | `EnterpriseDocumentQaService.answer()` | Main method; read top to bottom. | This is where the architecture becomes executable. |
| 06 | `evaluate_question()` | Blocks malformed or secret-like requests. | Unsafe text stops before retrieval. |
| 07-11 | `EnterpriseDocumentIndex.search()` | Token score, metadata filters, Access Control List checks, classification checks. | Retrieval enforces enterprise access before answering. |
| 12 | `stale_chunk_ids()` | Compares evidence freshness to `min_updated_at`. | Stale source material routes to review. |
| 13 | `conflicting_refund_windows()` | Detects contradictory source facts. | Conflicting evidence routes to review. |
| 14 | `_citation()` | Converts retrieval hits into citations. | Answers carry evidence, not just text. |
| 16 | `ExtractiveAnswerComposer.compose()` | Builds answer from the top cited source. | Generation happens only after controls pass. |
| 17-18 | `_finish()` and `AuditLog.write()` | Saves idempotency result and audit event. | Retry behavior and terminal decisions are inspectable. |

## Main Method

Read [EnterpriseDocumentQaService.answer()](app/service.py) in one sitting.

It has eight control gates:

1. **Idempotency gate**: repeated keys return the stored result before retrieval.
2. **Request policy gate**: malformed or secret-like requests are denied.
3. **Retrieval scoring gate**: only chunks sharing query tokens can match.
4. **Metadata gate**: filters narrow the source set.
5. **Access gate**: Access Control List groups and classification clearance are checked.
6. **Freshness gate**: stale evidence routes to review.
7. **Conflict gate**: contradictory facts route to review.
8. **Answer gate**: final answer is composed only from cited evidence.

## Scenario Walkthroughs

### Accessible Answer

Expected result:

- status is `answered`
- answer contains source text
- citation includes document ID and source Uniform Resource Identifier

Test to read:

- `test_answer_uses_accessible_document_and_citation()`

### Restricted Evidence

Expected result:

- user sees only permitted source text
- denied matching chunk is counted
- restricted text is not leaked

Test to read:

- `test_access_control_counts_denied_matching_chunks_without_leaking_text()`

### Stale Evidence

Expected result:

- status is `needs_review`
- reason includes `stale_evidence`
- stale chunk ID is listed

Test to read:

- `test_stale_evidence_routes_to_review()`

### Idempotent Replay

Expected result:

- second request returns original answer
- second result has `replayed=true`
- no second audit event is written

Test to read:

- `test_idempotency_replays_original_answer_without_new_audit_event()`

## Learning Exercises

1. Add a document owner field and route owner-owned documents higher in ranking.
2. Add a tenant-specific classification policy.
3. Add a citation formatter that includes page number or section heading.
4. Add an answer confidence score based on retrieval score and source freshness.
5. Add a fake vector-search adapter behind the same retrieval contract.
