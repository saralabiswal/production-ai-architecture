# Chapter 22: Enterprise RAG

The Enterprise RAG reference implementation is the evidence-handling companion to the gateway. The gateway controls model access. Enterprise RAG controls what the model is allowed to know.

This chapter is a reading guide for retrieval, chunking, permission filtering, citations, and no-answer behavior.

## The Naive Approach

The naive way to read the code is to start with generation.

Let us look at why that misses the architecture.

Figure 22-1. Generation is late in Enterprise RAG.

```text
generation.py
    ^
    |
service.py <- retrieval.py <- chunking.py <- schemas.py
```

As shown in Figure 22-1:

1. Generation is only the final answer step.
2. The important controls happen before it.
3. Chunks carry permissions and metadata.
4. Retrieval filters evidence before composition.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Generator-first reading | High | The answer text is more visible than evidence controls | Readers miss permission filtering and no-answer behavior |
| Chunk metadata ignored | High | Chunking looks like preprocessing | Source permissions and freshness appear optional |
| Citations treated as formatting | High | Citation objects are read late | Grounding becomes cosmetic instead of structural |
| Tests skipped | Medium | Behavior looks obvious from code | Permission, conflict, and freshness scenarios are missed |

Read the evidence path first.

## Step 1: Read the Data Shapes

Let us start with schemas and chunks.

Figure 22-2. Documents become governed chunks.

```text
Document
   |
   v
chunk_document()
   |
   v
Chunk with ACL, metadata, source URI, updated_at
```

As shown in Figure 22-2:

1. Documents carry ACL groups and metadata.
2. Chunking preserves source controls.
3. Retrieval operates on chunks, not whole documents.
4. Citations later point back to these chunks.

Read `app/schemas.py`, then `app/chunking.py`.

## Step 2: Read Retrieval Before Generation

Let us follow the search path.

Figure 22-3. Retrieval filters before answering.

```text
Query
  |
  v
Metadata filter
  |
  v
ACL filter
  |
  v
Freshness sort
  |
  v
Hits
```

As shown in Figure 22-3:

1. Metadata narrows candidates.
2. ACL filters remove inaccessible chunks.
3. Freshness breaks ties.
4. Denied chunks are counted.

This is the heart of enterprise RAG. The model never sees denied evidence.

## Step 3: Read Answer Statuses

Let us see how the service responds.

Figure 22-4. The service can answer, refuse, or route review.

```text
Retrieval hits
     |
     +--> no_answer
     +--> needs_review
     +--> answered with citations
```

As shown in Figure 22-4:

1. No accessible evidence returns no answer.
2. Conflicting evidence returns needs review.
3. Supported evidence returns an answer with citations.
4. Tests verify each status.

The response status is as important as the answer text.

## Production Runtime Flow

Let us walk through the code.

1. `app/schemas.py` defines documents, chunks, requests, citations, and answers.
2. `app/chunking.py` turns documents into controlled chunks.
3. `app/retrieval.py` ingests chunks and searches with filters.
4. `EnterpriseRagService.answer()` orchestrates the query path.
5. The no-hit branch returns `no_answer`.
6. Conflict detection returns `needs_review`.
7. Citation building creates source-backed evidence.
8. `generation.py` composes from allowed hits.
9. Tests prove permission filtering, metadata filtering, citations, conflicts, and freshness.

This is RAG as a governed evidence system.

## Key Design Decision: Search Demo or Enterprise Evidence System

Option A: search demo

Pros:
- Easy to explain.
- Fast to build.
- Good for public docs.

Cons:
- Permissions are weak.
- Citations are cosmetic.
- No-answer and conflict behavior arrive late.

Option B: enterprise evidence system

Pros:
- Source controls travel with chunks.
- Retrieval enforces permissions.
- Answers cite exact evidence.
- Conflicts and no-answer are typed states.

Cons:
- More schemas and tests.
- Retrieval path is more complex.
- Some queries return no answer.

The reference implementation chooses Option B.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Main files to read first | `schemas.py`, `chunking.py`, `retrieval.py`, `service.py` |
| Core scenarios | permission filtering, citations, metadata, conflicts, freshness |
| Terminal statuses | answered, no_answer, needs_review |
| Audit-worthy evidence | document ID, chunk ID, source URI, denied count |

The code is small because the architecture is isolated.

## The Decision We Almost Got Wrong

The tempting decision was to read the answer generator first.

It looked natural because RAG seems to end with generated text. The failure is educational. The reader misses that answer quality depends on evidence boundaries.

The non-obvious problem was that generation is replaceable. Permission-aware retrieval is not.

Read retrieval first.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Document/chunk schemas, ACL-aware retrieval,   |
|             metadata filters, citations, no-answer and     |
|             needs-review statuses, behavior tests          |
| Defer this: External vector database and advanced reranker |
| Skip this: Generation before permission filtering          |
| Risk accepted: Simple token overlap retrieval for teaching |
+------------------------------------------------------------+
```

The reference implementation makes the control path visible.

## Reference Code

Start with `examples/enterprise-rag/app/service.py` and `examples/enterprise-rag/IMPLEMENTATION_GUIDE.md`. Then use `examples/enterprise-rag/tests/test_enterprise_rag.py` as executable documentation.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-22`.

## Wrap Up

After this chapter, the system can:

- read Enterprise RAG as an evidence-control path
- understand why chunks carry permissions and metadata
- distinguish no answer, needs review, and answered states
- use tests to verify retrieval governance

It still cannot:

- walk through bounded planning, tools, and checkpoints in the agent implementation

That is the job of the next chapter.

Design principle:

In Enterprise RAG, retrieval governance is the architecture. Generation is the final step.
