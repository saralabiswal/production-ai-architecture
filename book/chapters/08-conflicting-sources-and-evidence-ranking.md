# Chapter 8: Conflicting Sources and Evidence Ranking

A retailer launches an AI product assistant. It answers compatibility questions from catalog data, product manuals, and support articles. A customer asks whether a camera works with a specific mount. The catalog says yes. The support article says no after a recall. The model answers yes because the catalog has stronger keyword overlap.

The answer is grounded. It is still wrong.

Conflicting evidence must be a first-class outcome. A production RAG system should detect disagreement, rank evidence by authority and freshness, and refuse to answer when automatic resolution is unsafe.

## The Naive Approach

The naive design gives the model all retrieved sources and asks it to synthesize.

Let us look at the shape.

Figure 8-1. The naive design asks the model to resolve disagreement.

```text
Question
   |
   v
Retrieved sources
   |
   v
LLM synthesis
   |
   v
Single answer
```

As shown in Figure 8-1:

1. Retrieval returns several sources.
2. The model receives all selected evidence.
3. The model writes one answer.
4. Conflict detection is implicit, if it happens at all.

This works when sources agree. It fails when sources disagree and the system must explain why.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Silent conflict resolution | Critical | The model chooses one source without policy | Users act on a disputed or superseded fact |
| No authority model | Critical | Catalog, legal, support, and policy sources are ranked only by relevance | Lower-authority evidence can override official guidance |
| Missing review route | High | Disagreement still produces an answer | High-impact conflicts bypass human judgment |
| Weak claim extraction | High | Sources are not normalized into comparable claims | The system cannot tell whether facts agree or conflict |
| Poor source freshness | Medium | Recency is not part of ranking | Old evidence can outrank current corrections |
| Incomplete audit | Medium | Audit stores sources but not conflict reason codes | Reviewers cannot see why the system answered or refused |

The naive design treats disagreement as a prompt challenge. Production treats it as a workflow state.

The first control is claim extraction.

## Step 1: Extract Comparable Claims

Let us turn evidence into claims the system can compare.

Figure 8-2. Retrieved evidence becomes normalized claims.

```text
Retrieved evidence
       |
       v
Claim extraction
       |
       +--> product = compatible
       +--> product = not compatible
       +--> policy = requires review
```

As shown in Figure 8-2:

1. Evidence is grouped into claims about the same subject.
2. Claims are normalized into comparable values.
3. Each claim retains source ID, version, authority, and timestamp.
4. The system can detect agreement or disagreement before answer generation.

The model may help extract claims, but conflict detection should not depend on prose synthesis. The system needs structured evidence groups.

Now the system can see disagreement. The next problem is deciding what to do with it.

## Step 2: Rank Evidence by Authority and Freshness

Let us add source policy to ranking.

Figure 8-3. Evidence ranking uses more than relevance.

```text
Claims
  |
  v
Authority + freshness + relevance
  |
  v
Resolve, answer, or review
```

As shown in Figure 8-3:

1. Authority ranks official policy above informal notes.
2. Freshness prefers current documents over superseded sources.
3. Relevance still matters, but it does not overrule policy.
4. Unresolvable conflicts route to review.

In e-commerce, current inventory and product data should outrank old marketing copy. In legal review, approved playbooks outrank draft comments. In support workflows, a recall notice can override a product manual.

Some conflicts are resolvable. Others should stop the answer.

## Step 3: Make Conflict a Typed Outcome

Let us make disagreement visible to callers and reviewers.

Figure 8-4. Conflict handling returns a typed outcome instead of forced synthesis.

```text
Conflict detector
       |
       +--> answered
       +--> no_answer
       +--> needs_review
       |
       v
Audit with claims and citations
```

As shown in Figure 8-4:

1. Agreement can produce an answer with citations.
2. Missing evidence returns no answer.
3. Unresolved disagreement returns needs review.
4. Audit records claim groups, source IDs, reason codes, and terminal status.

This is a product design choice as much as an architecture choice. The system must be allowed to say, "The sources disagree."

## Production Runtime Flow

Let us walk through conflicting-source RAG.

1. The user asks a question with tenant, user, filters, and idempotency key.
2. Request policy validates the query and access context.
3. Retrieval returns only accessible evidence.
4. Claim extraction normalizes evidence into comparable claims.
5. Conflict detection groups claims by subject and value.
6. Authority and freshness policy rank claim groups.
7. If evidence is missing, the system returns `no_answer`.
8. If claims conflict and policy cannot resolve them, the system returns `needs_review`.
9. If claims agree or policy resolves them, the answer composer uses cited evidence.
10. Audit records citations, claim groups, conflict status, authority policy, and reason codes.

The model is no longer responsible for hiding uncertainty.

## Key Design Decision: Always Answer or Preserve Disagreement

The product pressure is to answer. The architecture pressure is to be correct.

Option A: always synthesize an answer

Pros:
- Smooth user experience.
- Fewer review queues.
- Easier to demo.

Cons:
- Disputed facts become confident answers.
- Reviewers cannot see what was overridden.
- Source owners do not learn about contradictory documents.
- High-impact answers can be wrong even when cited.

Option B: preserve disagreement as a terminal state

Pros:
- Users see when sources conflict.
- Reviewers receive structured claim groups and citations.
- Source owners can correct underlying data.
- The system avoids false certainty.

Cons:
- More requests route to review.
- Product teams must design useful conflict responses.
- Evaluation must measure conflict detection, not only answer quality.

For enterprise and regulated contexts, Option B is the safer default. A no-answer or review state is better than a confident answer from disputed evidence.

## Back-of-the-Envelope

Let us size conflict handling for a mixed source corpus.

| Item | Assumption |
| --- | --- |
| Retrieved evidence | top 20 accessible chunks per query |
| Claim extraction target | 400 ms p95 |
| Conflict detection target | 100 ms p95 |
| Conflict rate | 3 percent of answered queries |
| Review route | 40 percent of detected conflicts |
| Review packet | source IDs, claim groups, authority scores, freshness status |
| Source correction loop | weekly report to document owners |

The conflict rate may look small. The impact is not. The queries that conflict often involve policy changes, recalls, legal terms, or operational exceptions.

## The Decision We Almost Got Wrong

The tempting decision was to prefer the newest source automatically.

It looked correct. Recency is easy to explain, and stale documents caused previous incidents. The failure appeared when a new draft article contradicted an approved policy. The draft was newer. It was not authoritative.

The non-obvious problem was that freshness and authority are different signals.

We changed the design by ranking evidence with both. Newer unofficial evidence could trigger review, but it could not automatically override approved policy.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Claim extraction for top evidence, source      |
|             authority labels, freshness checks, conflict   |
|             reason codes, needs-review response            |
| Defer this: Automated source-owner correction workflows    |
|             and advanced claim clustering                  |
| Skip this: Prompt-only conflict resolution with no typed   |
|             conflict outcome                               |
| Risk accepted: Some ambiguous conflicts route to review    |
|             until authority rules improve                  |
+------------------------------------------------------------+
```

The minimum viable version must make conflict visible. Resolution can improve over time.

## Reference Code

Start with `examples/enterprise-rag/labs/07-25-conflicting-source-rag/app/service.py`. It shows accessible retrieval, claim extraction, conflict detection, review outcomes, citations, and audit.

Then compare `examples/enterprise-rag/labs/07-23-ecommerce-ai-search/app/service.py` and `examples/enterprise-rag/labs/07-14-legal-document-review/app/service.py` for ranking and authority decisions in different domains.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-08`.

## Wrap Up

After this chapter, the system can:

- detect when retrieved sources disagree
- rank evidence by authority, freshness, and relevance
- return no answer or needs review instead of forced synthesis
- audit claim groups, citations, and conflict reason codes

It still cannot:

- let agents plan and act safely across tools and state
- govern autonomy, checkpoints, and human review for workflows

Those are the jobs of Part III.

Design principle:

When trusted sources disagree, disagreement is the answer until policy proves otherwise.
