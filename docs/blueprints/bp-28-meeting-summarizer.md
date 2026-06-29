# BP-28 AI Meeting Summarizer for Thousands of Meetings Daily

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
| ID | BP-28 |
| Area | AI System Design |
| Difficulty | Medium |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

A meeting summarizer at scale is a batch-capable document processing system. It must enforce meeting access, protect interactive capacity, chunk long transcripts, summarize chunks, reduce final output, extract action items, and audit generated artifacts.

Core principle:

> Summarization scale comes from queueing and chunked map-reduce processing, not a single prompt.

## Core Requirements

- Accept meeting transcript, tenant, access groups, priority, and idempotency key.
- Enforce tenant and meeting access policy.
- Queue bulk summarization jobs.
- Chunk transcripts into bounded units.
- Summarize chunks independently.
- Reduce chunk summaries into a final summary.
- Extract action items.
- Audit terminal status and meeting ID.
- Replay duplicate requests without duplicate queue or audit writes.

## Logical Architecture

[Logical architecture diagram](../diagrams/meeting-summarizer/logical.md)

```text
Summarization request
  -> Access and priority policy
  -> Batch scheduler
  -> Transcript chunking
  -> Chunk summaries
  -> Reduced summary
  -> Action extraction
  -> Audit
  -> Summary response
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/meeting-summarizer/runtime-sequence.md)

1. Client submits a meeting summary job.
2. Service checks idempotency key.
3. Policy validates tenant, access groups, and priority.
4. Bulk jobs are queued.
5. Normal jobs chunk the transcript.
6. Chunk summaries are generated.
7. Reducer combines chunk summaries.
8. Action items are extracted.
9. Audit records terminal status.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Tenant mismatch | Return `policy_denied` |
| Access denied | Return `policy_denied` |
| Invalid priority | Return `policy_denied` |
| Bulk priority | Return `queued` |
| Empty transcript | Return summary explaining no content |
| Duplicate request | Return prior response without duplicate queue |

## Security and Governance

- Keep summary access aligned with transcript access.
- Apply tenant, meeting, classification, and retention policies.
- Store summaries as generated artifacts with trace IDs.
- Preserve evidence spans or timestamps for important decisions.
- Audit reads, generated outputs, and reviewer corrections.
- Track queue age and summarization quality.

## Reference Implementation Shape

The runnable reference lab lives in [examples/enterprise-rag/labs/bp-28-meeting-summarizer](../../examples/enterprise-rag/labs/bp-28-meeting-summarizer/).

```text
examples/enterprise-rag/labs/bp-28-meeting-summarizer/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    policy.py
    scheduler.py
    chunking.py
    summarizer.py
    audit.py
  tests/
    test_meeting_summarizer.py
```

## Related Material

- [Meeting Summarizer Lab](../../examples/enterprise-rag/labs/bp-28-meeting-summarizer/)
- [Meeting Summarizer Diagram Package](../diagrams/meeting-summarizer/)
- [Enterprise RAG Example](../../examples/enterprise-rag/)
