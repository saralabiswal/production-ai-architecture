# Multi-modal Search Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the Multi-modal Search lab as an implementation, not just as a runnable demo.

Use it with:

- [README.md](README.md) for quick start and behavior examples
- [Code Calling Sequence](../../../../docs/diagrams/multimodal-search/code-calling-sequence.md) for the numbered runtime flow
- [MultiModalSearchService.search()](app/service.py) as the main code path
- [test_multimodal_search.py](tests/test_multimodal_search.py) as executable proof of behavior

## Mental Model

Multi-modal search is retrieval across different evidence forms.

A user may type one text query, but the answer may live in a document body, image label, optical character recognition text, audio transcript, video transcript, or metadata. The search system needs to normalize those signals, score them, enforce permissions, and return only results the user can access.

Main idea:

```text
Search request
  -> idempotency check
  -> request policy
  -> modality and metadata narrowing
  -> multi-signal scoring
  -> Access Control List and classification checks
  -> ranking
  -> audit
  -> stable response
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [tests/test_multimodal_search.py](tests/test_multimodal_search.py) | Executable search scenarios | You want the fastest behavior overview. |
| [app/schemas.py](app/schemas.py) | User, asset, query, hit, response, and audit contracts | You want the data shapes. |
| [app/service.py](app/service.py) | Main orchestrator | You want the architecture in executable form. |
| [app/index.py](app/index.py) | Search index and rank ordering | You want retrieval flow. |
| [app/scoring.py](app/scoring.py) | Token overlap and score fusion | You want ranking behavior. |
| [app/policy.py](app/policy.py) | Request validation and access control | You want security boundaries. |
| [app/audit.py](app/audit.py) | Terminal audit trail | You want decision evidence. |

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `SearchAsset(...)` in tests | Builds text, image, audio, and video assets. | Tests show how different modalities enter one index. |
| 02 | `service.ingest(...)` | Loads extracted signals into the index. | Search serving should not run expensive media extraction. |
| 03 | `SearchQuery(...)` | Builds query, user, modalities, filters, and idempotency key. | The query contract carries security and product context. |
| 04 | `MultiModalSearchService.search()` | Main method; read top to bottom. | This is where search becomes a controlled workflow. |
| 05 | `evaluate_query()` | Blocks invalid requests. | Unsupported modalities stop before index scoring. |
| 06 | `index.search()` | Narrows candidates, scores, filters access, and ranks. | The index owns retrieval mechanics. |
| 07 | `score_asset()` | Scores title, text, visual labels, optical character recognition, and transcript. | This is the deterministic stand-in for embedding fusion. |
| 08 | `user_can_access()` | Enforces groups and classifications. | Access control is a hard boundary, not a scoring hint. |
| 09 | `audit.write()` | Records terminal search evidence. | Search systems need traceability. |

## Main Method

Read [MultiModalSearchService.search()](app/service.py) in one sitting.

It has four control gates:

1. **Idempotency gate**: repeated keys return stored results.
2. **Request policy gate**: malformed requests stop early.
3. **Retrieval gate**: modality, metadata, scoring, and access checks happen in the index.
4. **Audit gate**: every terminal search decision is recorded.

## Why There Is No Cloud Provider Adapter Here

This lab focuses on the search architecture boundary. In production, provider-specific code usually lives behind extraction, embedding, vector index, and reranking interfaces, not directly in the request service.

The broad Enterprise RAG example already shows optional cloud model adapters. This lab keeps the serving path uncluttered and shows where those provider clients would be plugged in through [production_reference.py](production_reference.py).

## Learning Exercises

1. Add separate text and image embedding vectors to each asset.
2. Add a two-stage retrieval flow: fast vector recall then reranking.
3. Add query-by-image by accepting image labels or an image embedding reference.
4. Add freshness weighting for newer assets.
5. Add explainability showing which modality contributed most to the final rank.
