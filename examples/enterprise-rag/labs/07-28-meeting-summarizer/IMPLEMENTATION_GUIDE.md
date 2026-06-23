# Meeting Summarizer at Scale Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [MeetingSummarizerService.summarize()](app/service.py) and [test_meeting_summarizer.py](tests/test_meeting_summarizer.py).

## Mental Model

Meeting summarization at scale is a batch-capable document pipeline.

```text
Summarization request
  -> access policy
  -> batch scheduling
  -> transcript chunking
  -> chunk summaries
  -> reduce summary
  -> action item extraction
  -> audit
```

Large meeting volumes should protect interactive capacity by queueing bulk jobs while still keeping access, audit, and idempotency consistent.

## Main Gates

1. **Idempotency gate**: duplicate keys avoid duplicate queued jobs.
2. **Tenant gate**: request tenant must match meeting tenant.
3. **Access gate**: requester groups must overlap meeting owner groups.
4. **Scheduling gate**: bulk jobs are queued.
5. **Chunking gate**: long transcripts become bounded chunks.
6. **Reduce gate**: chunk summaries become a final summary.
7. **Action gate**: explicit action markers become action items.
8. **Audit gate**: terminal outcome is recorded.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main control flow |
| `policy.py` | Access and priority checks |
| `scheduler.py` | Bulk queue behavior |
| `chunking.py` | Transcript chunking |
| `summarizer.py` | Map summaries, reduce summary, action extraction |
| `audit.py` | Summarization evidence |

## Learning Exercises

1. Add speaker diarization metadata.
2. Add per-tenant retention policy.
3. Add async worker status updates.
4. Add summary quality evaluation.
5. Add topic and decision extraction.
