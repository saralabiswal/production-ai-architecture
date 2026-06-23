# Chapter 5: Enterprise Document Q&A

A pharmaceutical company deploys an internal document Q&A tool for research teams. The demo works well. Scientists ask questions and receive concise answers with source links. Then a user in one research group asks about a compound review. The system answers from a document owned by a different group. The answer is accurate. The access control failure is not.

The company does not have a retrieval quality problem. It has a permission boundary problem.

Enterprise document Q&A is not a prompt wrapped around search. It is a governed retrieval system. The answer must come only from evidence the user is allowed to see, and the system must prove which evidence was used.

## The Naive Approach

The naive design indexes documents and sends the top matches to a model.

Let us look at the first version.

Figure 5-1. The naive RAG design retrieves text and asks the model to answer.

```text
Question
   |
   v
Search index
   |
   v
Top chunks
   |
   v
LLM
   |
   v
Answer
```

As shown in Figure 5-1:

1. The question searches a shared index.
2. The top chunks are sent to the model.
3. The model composes an answer.
4. The answer may include source links if the prompt asks for them.

This is enough for public documentation. It is not enough for enterprise knowledge.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Unauthorized evidence exposure | Critical | Retrieval does not enforce ACLs before model input | Restricted documents can leave their access boundary |
| Missing audit evidence | Critical | The system does not record chunk IDs and denied counts | Security review cannot reconstruct what the model saw |
| No classification control | High | Internal, confidential, and restricted documents share one path | Sensitive data can be mixed into ordinary answers |
| Stale source usage | High | Index freshness is not checked at answer time | Users receive superseded policy or research guidance |
| Unsupported answers | High | The model fills gaps when evidence is weak | Users trust claims no accessible source supports |
| Weak citation policy | Medium | Citations are formatting, not validation | Links may not prove the answer's claims |

The naive design is reasonable for a prototype over non-sensitive content. The failure is using the same shape for documents with owners, access groups, classifications, and retention rules.

The first control is query-time authorization.

## Step 1: Add Permission-Aware Retrieval

Let us add the access boundary before evidence reaches the model.

Figure 5-2. Authorization filters candidate evidence before answer generation.

```text
Question + user context
        |
        v
Candidate retrieval
        |
        v
ACL and classification filter
        |
        v
Allowed evidence
```

As shown in Figure 5-2:

1. The request carries tenant, user, groups, and allowed classifications.
2. Retrieval returns candidate chunks.
3. ACL and classification checks remove chunks the user cannot read.
4. Only allowed evidence moves forward.

The model is not trusted to filter evidence. It never receives restricted chunks. The service can count denied matches for audit without exposing the restricted content.

Permission-aware retrieval prevents the highest-risk failure. The next problem is whether the allowed evidence is current and sufficient.

## Step 2: Add Freshness, Citations, and No-Answer Behavior

Let us trace the evidence after authorization.

Figure 5-3. Evidence must pass freshness and citation checks before answer composition.

```text
Allowed evidence
       |
       v
Freshness check
       |
       v
Citation builder
       |
       v
Answer, no_answer, or needs_review
```

As shown in Figure 5-3:

1. Freshness checks reject or flag stale sources.
2. Citations are built from document IDs, chunk IDs, source URIs, and versions.
3. If no allowed evidence remains, the system returns `no_answer`.
4. If evidence is stale or conflicting, the system returns `needs_review`.

This is the difference between RAG as a demo and RAG as a system. The service owns no-answer behavior. The model does not invent an answer when evidence is missing.

Now the system can answer from permitted evidence. The next problem is proving what happened.

## Step 3: Add Audit and Evaluation

Let us look at what the document Q&A service must record.

Figure 5-4. The audit record preserves request, evidence, and terminal status.

```text
Terminal result
      |
      v
Audit event
      |
      +--> request_id
      +--> user and tenant
      +--> filters
      +--> returned chunk IDs
      +--> denied evidence count
      +--> status and reason codes
```

As shown in Figure 5-4:

1. The audit event names the request and caller.
2. It records filters and evidence IDs.
3. It records how many candidate matches were denied.
4. It records whether the result was answered, no answer, review, or policy denied.

Evaluation then checks permission behavior, citation correctness, groundedness, and no-answer correctness. Answer quality is not enough. A beautiful answer from forbidden evidence is a failure.

## Production Runtime Flow

Let us walk through an enterprise document Q&A request.

1. The user submits a question with tenant, user, groups, filters, and idempotency key.
2. The service checks for an existing terminal result.
3. Request policy validates question shape, top-k limits, and supported filters.
4. Retrieval searches candidate chunks using query text and metadata filters.
5. ACL and classification filters remove chunks the user cannot access.
6. If no accessible evidence remains, the service returns `no_answer`.
7. The service builds citations from allowed chunks.
8. Freshness and conflict checks decide whether review is required.
9. The answer composer sees only allowed cited evidence.
10. The terminal response is stored by idempotency key.
11. Audit records returned citations, denied counts, status, and reason codes.
12. Evaluation samples the result for groundedness and access correctness.

The model sees evidence late. Authorization happens first.

## Key Design Decision: Filter at Index Time or Query Time

Every enterprise RAG system must decide where permissions are enforced.

Option A: index-time separation only

Pros:
- Faster query path.
- Simpler retrieval filters for common groups.
- Useful for hard tenant isolation.

Cons:
- Permission changes require reindexing or complex invalidation.
- Group membership changes can lag behind access decisions.
- Shared documents across groups create duplication.
- Audit still needs query-time evidence of access.

Option B: query-time authorization with tenant-aware indexes

Pros:
- Current user permissions are applied at answer time.
- Group and classification changes take effect without full reindexing.
- Denied evidence can be counted without disclosure.
- Audit can prove which evidence was filtered.

Cons:
- Adds latency to retrieval.
- Requires permission metadata on every chunk.
- Needs careful cache keys and authorization tests.

For enterprise document Q&A, Option B is usually required. Index-time partitioning helps, but query-time authorization is the control that prevents unauthorized evidence from reaching the model.

## Back-of-the-Envelope

Let us size a practical deployment.

| Item | Assumption |
| --- | --- |
| Documents | 2 million source documents |
| Chunks | 40 million chunks |
| Query volume | 30 requests per second peak |
| Retrieval candidates | top 50 before authorization |
| Allowed evidence | top 5 to 8 chunks after filtering |
| Retrieval and filtering target | 700 ms p95 |
| Answer generation target | 3.5 seconds p95 |
| Audit writes | one terminal event per request |
| Evaluation sample | 2 percent of answered and no-answer results |

At this size, retrieval quality and permission correctness have equal weight. A 700 ms retrieval path is acceptable if it prevents restricted evidence from entering a model context.

## The Decision We Almost Got Wrong

The tempting decision was to trust the vector index to handle permissions through metadata filters.

It looked correct. Every chunk had group metadata, and the query included the user's groups. The failure appeared when group membership changed between indexing and query time. A user removed from a project still matched project chunks through stale metadata.

The non-obvious problem was that permission metadata in the index is not the same as authorization at query time.

We changed the design by keeping permission metadata on chunks, but enforcing access in the service before answer composition. The model never saw denied evidence.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Chunk metadata with ACL groups, query-time     |
|             authorization, citation builder, no-answer     |
|             behavior, audit with chunk IDs                 |
| Defer this: Hybrid reranking, advanced conflict resolution,|
|             and automated source-owner workflows           |
| Skip this: Shared index answers without authorization      |
|             before model context                           |
| Risk accepted: Some stale or conflicting answers route     |
|             to review instead of automatic response        |
+------------------------------------------------------------+
```

The minimum viable version protects evidence boundaries first. Quality improvements come after that.

## Reference Code

Start with `examples/enterprise-rag/labs/07-03-enterprise-document-qa/app/service.py`. It shows idempotency, request policy, retrieval, ACL filtering, citations, freshness, conflicts, and audit.

Then compare `examples/enterprise-rag/app/service.py` for the smaller reference implementation of retrieval and citation handling.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-05`.

## Wrap Up

After this chapter, the system can:

- answer questions only from evidence the user is authorized to see
- return no answer when accessible evidence is missing
- cite the documents and chunks that support each answer
- audit denied evidence counts without disclosing restricted content

It still cannot:

- handle complex freshness, legal review, and financial extraction requirements in detail
- rank mixed media and conflicting sources across modalities

Those are the jobs of the next three chapters.

Design principle:

The model only sees allowed evidence. Authorization is a service responsibility.
