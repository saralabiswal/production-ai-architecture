# Chapter 6: Retrieval with Permissions, Freshness, and Citations

A global financial institution rolls out document search across risk, legal, and operations teams. The first release answers policy questions accurately. The second release adds contract review and invoice processing. Then a regulator asks why a credit memo was processed from an outdated policy document. The system has a citation, but the citation points to a stale source.

The answer was sourced. It was not valid.

Production retrieval needs more than relevance. It needs permission enforcement, freshness checks, citation resolution, and review routing when evidence is risky or incomplete.

## The Naive Approach

The naive design treats retrieval as ranking.

Let us look at the relevance-only path.

Figure 6-1. The naive retriever returns the most similar chunks.

```text
Query
  |
  v
Retriever
  |
  v
Top ranked chunks
  |
  v
Answer
```

As shown in Figure 6-1:

1. The query retrieves similar chunks.
2. The highest scoring chunks are selected.
3. The answer uses the selected text.
4. Permissions, freshness, and source authority are secondary concerns.

This is useful for prototypes. It fails when the system serves users with different access rights and documents with different authority levels.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Permission bypass | Critical | Similarity ranking ignores current user access | Restricted legal or financial evidence can enter the answer |
| Stale authority | Critical | Recentness and policy version are not checked | Users act on superseded terms or outdated procedures |
| Weak citation evidence | High | Citations are links, not validated source records | The system cannot prove which clause or field supported the result |
| Missing review routing | High | Risky or invalid evidence still produces an answer | Legal or financial decisions proceed without expert review |
| Poor denied-result accounting | Medium | Denied matches are dropped silently | Teams cannot diagnose access or recall problems |
| No source lineage | Medium | Extraction loses document, page, clause, or field origin | Audit cannot reconstruct the evidence chain |

The naive retriever answers the wrong question. It asks, "What is similar?" Production asks, "What is similar, permitted, current, authoritative, and citeable?"

The first fix is to carry source controls with every chunk.

## Step 1: Preserve Source Controls During Ingestion

Let us move upstream to the ingestion pipeline.

Figure 6-2. Source controls travel with every extracted unit.

```text
Source document
       |
       v
Extraction and chunking
       |
       v
Chunk + ACL + classification + version + source URI
       |
       v
Index
```

As shown in Figure 6-2:

1. Ingestion reads document metadata and permissions.
2. Chunking preserves source URI, document ID, version, classification, and access groups.
3. Extraction preserves field or clause evidence when the source is structured.
4. The index stores retrieval text with governance metadata.

This matters in legal review and financial document processing. A clause finding without its matter access, playbook citation, and source evidence is not useful. An extracted invoice amount without document type, field confidence, and validation status should not move money.

Source controls are now available. The next problem is enforcing them at query time.

## Step 2: Enforce Access and Freshness at Retrieval Time

Let us trace candidate evidence through the retrieval gate.

Figure 6-3. Retrieval candidates pass through access and freshness gates.

```text
Candidate chunks
       |
       v
Access filter
       |
       v
Freshness and authority check
       |
       v
Allowed evidence or review
```

As shown in Figure 6-3:

1. Access filters remove chunks the caller cannot read.
2. Freshness checks compare source versions and updated timestamps to policy thresholds.
3. Authority checks prefer approved playbooks, current policy documents, or system-of-record data.
4. Stale or risky evidence routes to review instead of automatic answer.

The service should count denied matches without exposing their text. It should also distinguish no evidence from no authorized evidence. Those are different operational signals.

Evidence is now allowed and current. The next problem is proving the answer.

## Step 3: Make Citations Validatable

Let us look at citations as data, not decoration.

Figure 6-4. A citation names the exact evidence record.

```text
Answer claim
     |
     v
Citation
     |
     +--> document_id
     +--> chunk_id or field_id
     +--> source_uri
     +--> version
     +--> quote or extracted value
```

As shown in Figure 6-4:

1. Each citation points to a stable evidence record.
2. The citation includes source version and location.
3. The answer can be checked against cited text or extracted fields.
4. Audit stores citation IDs and validation status.

This is what separates a source-looking answer from a grounded answer. A legal review packet should cite playbook rules and extracted clauses. A financial extraction should cite fields and validation results. A document Q&A answer should cite chunks that support the claim.

## Production Runtime Flow

Let us walk through retrieval with permissions, freshness, and citations.

1. Ingestion extracts text, fields, clauses, metadata, access groups, classification, source URI, and version.
2. The index stores retrieval content with source controls attached.
3. A user submits a query with tenant, user, groups, filters, and idempotency key.
4. Request policy checks supported filters and access preconditions.
5. Retrieval returns candidate evidence by relevance.
6. Access filters remove unauthorized evidence.
7. Freshness and authority checks evaluate source age, approved playbooks, or system-of-record status.
8. Citation records are built from allowed evidence.
9. Validation decides answered, no answer, needs review, or policy denied.
10. Audit records returned evidence IDs, denied counts, freshness status, citation status, and reason codes.

The retriever ranks. The service governs.

## Key Design Decision: Relevance First or Governance First

Retrieval teams often optimize ranking before controls.

Option A: relevance-first retrieval

Pros:
- Improves demo answer quality quickly.
- Easier to benchmark with search metrics.
- Reduces early implementation complexity.

Cons:
- Unauthorized or stale sources can rank highly.
- Citations may prove relevance but not validity.
- Retrofitting access and freshness later requires index and schema changes.

Option B: governance-first retrieval

Pros:
- Permission, freshness, and lineage are built into the data model.
- Citations can be audited and validated.
- Review routing becomes a natural terminal state.
- Ranking improves within safe boundaries.

Cons:
- Requires more ingestion metadata.
- Adds query-time filtering latency.
- Needs stronger tests for no-answer and review behavior.

For enterprise retrieval, Option B is the right foundation. Relevance matters only after the evidence is allowed and valid.

## Back-of-the-Envelope

Let us size the retrieval path.

| Item | Assumption |
| --- | --- |
| Source repositories | 12 systems across legal, finance, and operations |
| Indexed evidence units | 60 million chunks, fields, and clauses |
| Candidate recall | top 100 before filters |
| Returned evidence | top 5 to 10 after filters |
| Access filter target | under 100 ms p95 |
| Freshness check target | under 150 ms p95 |
| Citation validation target | under 80 ms p95 |
| Review route | 5 percent of legal or financial requests |

The extra checks add latency. They also prevent the system from giving a confident answer from a stale contract clause or invalid financial field.

## The Decision We Almost Got Wrong

The tempting decision was to add citations at the end of answer generation.

It looked correct. The model produced an answer and then listed sources. The failure appeared during legal review. A citation pointed to the correct document, but not the clause that supported the claim. Counsel could not verify the answer without reading the whole contract.

The non-obvious problem was that citations must be built from evidence records before answer generation, not reconstructed from text after the answer exists.

We changed the design by making citations part of the evidence contract. The answer composer received cited evidence, and audit stored the citation IDs.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Chunk metadata, ACL filters, freshness checks, |
|             citation objects, no-answer and review states, |
|             audit with denied counts                       |
| Defer this: Complex authority ranking and reviewer         |
|             resolution workflows                           |
| Skip this: Model-written citations that are not tied to    |
|             source evidence records                        |
| Risk accepted: Low-confidence or stale evidence routes to  |
|             human review                                   |
+------------------------------------------------------------+
```

The minimum viable version makes evidence governable before making ranking sophisticated.

## Reference Code

Start with `examples/enterprise-rag/labs/07-03-enterprise-document-qa/app/service.py` for permission-aware retrieval and citations.

Then read `examples/enterprise-rag/labs/07-14-legal-document-review/app/service.py` and `examples/enterprise-rag/labs/07-31-financial-document-processing/app/service.py` to see review packets and governed extraction.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-06`.

## Wrap Up

After this chapter, the system can:

- preserve source controls through ingestion and retrieval
- filter evidence by current permissions before answer generation
- reject stale or risky evidence through review states
- produce citations that can be validated and audited

It still cannot:

- search across images, audio, video, and structured media with mixed ranking signals
- resolve conflicting claims across sources that disagree

Those are the jobs of the next two chapters.

Design principle:

Retrieval quality begins after permission, freshness, and citation integrity are guaranteed.
