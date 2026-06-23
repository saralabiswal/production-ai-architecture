# Chapter 7: Multi-Modal Search

A manufacturer builds an AI search tool for field technicians. The first version searches manuals. It helps. Then technicians ask for "the wiring layout from the photo in last year's repair video." The answer exists, but not as text. It is in a frame of a video, a label on a diagram, and a transcript segment three minutes later.

The search system does not fail because retrieval is weak. It fails because evidence is no longer only text.

Multi-modal search expands retrieval across text, images, audio, video, scanned documents, and metadata. The hard part is not only embeddings. The hard part is extracting signals, normalizing scores, enforcing permissions, and presenting mixed evidence without misleading the model or user.

## The Naive Approach

The naive design puts every asset into one vector index.

Let us look at the first version.

Figure 7-1. The naive multi-modal design treats every asset as one embedding.

```text
Assets
  |
  v
Embedding model
  |
  v
Vector index
  |
  v
Top results
```

As shown in Figure 7-1:

1. Documents, images, audio, and video are converted to embeddings.
2. Search returns nearest neighbors.
3. Results are ranked by vector similarity.
4. Permissions, modality confidence, and source lineage are handled later.

This can produce impressive demos. It fails when users need evidence they can trust.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Restricted media leakage | Critical | Media permissions are not enforced per source asset | Images, transcripts, or recordings can expose restricted content |
| Broken source lineage | Critical | Extracted labels or transcripts lose their source frame or timestamp | Audit cannot prove what evidence supported a result |
| Misleading rank fusion | High | Scores from text, OCR, labels, and transcripts are compared directly | Weak evidence can outrank authoritative evidence |
| Stale extraction | High | Media extraction versions are not tracked | Old captions or OCR errors keep influencing answers |
| Missing modality explanation | Medium | Results do not say why they matched | Users cannot tell whether a hit came from title, OCR, label, or transcript |
| Slow query path | Medium | Heavy extraction runs during search | Interactive search becomes unpredictable |

The naive design is useful for exploration. Production search needs an evidence pipeline.

The first control is offline extraction with lineage.

## Step 1: Extract Signals Before Query Time

Let us move extraction out of the synchronous search path.

Figure 7-2. Media extraction creates searchable evidence records.

```text
Source media
     |
     v
Extraction pipeline
     |
     +--> text
     +--> OCR
     +--> labels
     +--> transcript
     +--> key frames
     |
     v
Indexed evidence with source lineage
```

As shown in Figure 7-2:

1. Text, OCR, labels, transcripts, and key frames are extracted offline.
2. Each extracted signal keeps source URI, timestamp, page, frame, classification, and access groups.
3. Embedding and lexical indexes record model and extraction versions.
4. Query time retrieves prepared evidence instead of processing media from scratch.

Extraction quality is now observable. The next problem is ranking different signal types together.

## Step 2: Fuse Scores Across Modalities

Let us look at ranking with mixed evidence.

Figure 7-3. Rank fusion combines bounded candidates from multiple evidence types.

```text
Query
  |
  +--> Text index
  +--> OCR index
  +--> Image labels
  +--> Transcript index
          |
          v
   Score normalization
          |
          v
       Reranking
```

As shown in Figure 7-3:

1. Each modality returns bounded candidates.
2. Scores are normalized before comparison.
3. Reranking considers matched fields, source authority, freshness, and user intent.
4. The result explains which fields matched.

Without score normalization, one modality can dominate because of its scoring scale, not because of relevance. A transcript mention should not automatically outrank a current product manual. A visual label should not outweigh exact OCR text unless the route policy says it should.

Ranking is now more honest. The next problem is returning evidence safely.

## Step 3: Enforce Permissions and Shape Results

Let us trace the result after retrieval.

Figure 7-4. Access filtering and result shaping happen before response.

```text
Ranked candidates
       |
       v
Permission filter
       |
       v
Result shaper
       |
       +--> snippet
       +--> matched fields
       +--> source URI
       +--> reason codes
```

As shown in Figure 7-4:

1. Permission filters remove inaccessible assets and extracted signals.
2. Denied matching results are counted but not exposed.
3. Result shaping returns snippets, thumbnails, timestamps, and matched fields.
4. Audit records returned asset IDs, denied counts, model versions, and reason codes.

Multi-modal search is still retrieval. The same governance rules apply.

## Production Runtime Flow

Let us walk through a multi-modal search request.

1. Ingestion reads source assets with tenant, classification, metadata, and ACL groups.
2. Offline extraction creates text, OCR, labels, captions, transcripts, key frames, and embeddings.
3. A user submits a query with modalities, filters, top-k, and idempotency key.
4. Request policy validates query shape, modality choices, and limits.
5. Lexical and vector indexes return bounded candidate sets.
6. Field scoring computes text, OCR, label, transcript, metadata, and embedding matches.
7. Permission filters remove assets the caller cannot access.
8. Rank fusion normalizes and reranks accessible candidates.
9. Result shaping returns snippets, source links, timestamps, matched fields, and reason codes.
10. Audit records returned IDs, denied counts, query hash, extraction versions, and trace ID.

The answer is only as good as the evidence record behind it.

## Key Design Decision: Unified Embedding or Multi-Signal Retrieval

Teams often want one embedding space for every modality.

Option A: unified embedding first

Pros:
- Simple query architecture.
- Good demos for semantic similarity.
- Easier operational model at small scale.

Cons:
- Hard to explain why a result matched.
- Modality-specific signals lose detail.
- Permission and source lineage become harder to preserve.
- Exact matches, OCR, and metadata can be underweighted.

Option B: multi-signal retrieval with rank fusion

Pros:
- Preserves evidence type and source lineage.
- Supports exact text, OCR, labels, transcripts, metadata, and vectors.
- Makes result explanations and audit stronger.
- Lets ranking policy vary by domain.

Cons:
- More indexes and pipelines to operate.
- Requires score normalization and reranking tests.
- Evaluation must measure quality by modality.

For production search, Option B is the safer foundation. A unified embedding can be one signal, not the entire retrieval system.

## Back-of-the-Envelope

Let us size a mixed media corpus.

| Item | Assumption |
| --- | --- |
| Source assets | 15 million across documents, images, audio, and video |
| Extracted evidence records | 120 million text, OCR, label, transcript, and frame records |
| Query traffic | 50 requests per second peak |
| Candidate recall | 200 total candidates across modalities |
| Permission filter target | 150 ms p95 |
| Reranking target | 300 ms p95 |
| End-to-end search target | 1.2 seconds p95 |
| Evaluation slices | modality, repository, language, and query type |

At this scale, the synchronous query path cannot run extraction. It must retrieve already prepared evidence and make ranking decisions quickly.

## The Decision We Almost Got Wrong

The tempting decision was to store only generated image captions.

It looked correct. Captions made images searchable as text. The failure appeared when technicians searched for part numbers visible in diagrams. The captions described the image but omitted the exact labels. OCR had the answer. We had thrown it away.

The non-obvious problem was that each modality produces multiple evidence signals. Captions are useful, but they are not a substitute for OCR, labels, metadata, and source location.

We changed the design by indexing each signal separately and fusing results at query time.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Offline extraction for text, OCR, labels, and  |
|             transcripts; source lineage; ACL filtering;    |
|             matched-field result explanations              |
| Defer this: Advanced cross-modal reranking and feedback    |
|             learning loops                                 |
| Skip this: One opaque embedding index with no source       |
|             lineage or matched-field explanation           |
| Risk accepted: Some modalities have basic ranking until    |
|             evaluation data improves                       |
+------------------------------------------------------------+
```

The minimum viable version makes mixed evidence inspectable.

## Reference Code

Start with `examples/enterprise-rag/labs/07-07-multimodal-search/app/service.py`. It shows modality filters, access control, multi-signal scoring, result shaping, and audit.

Then compare `examples/enterprise-rag/labs/07-23-ecommerce-ai-search/app/service.py` for governed ranking and grounded answer composition over trusted catalog evidence.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-07`.

## Wrap Up

After this chapter, the system can:

- extract searchable evidence from text, images, audio, video, and metadata
- preserve source lineage and access controls for each evidence signal
- fuse modality scores without hiding why a result matched
- audit returned and denied multi-modal evidence

It still cannot:

- resolve contradictory facts across sources
- know when conflicting evidence should stop answer generation

That is the job of the next chapter.

Design principle:

Multi-modal search is evidence retrieval. Embeddings are one signal, not the system.
