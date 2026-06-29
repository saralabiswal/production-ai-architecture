# Meeting Summarizer at Scale Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small meeting summarization pipeline for blueprint `BP-28`.

It demonstrates access policy, batch scheduling, transcript chunking, map-reduce summarization, action item extraction, audit, and idempotency.

## What It Demonstrates

- meeting access control
- tenant mismatch denial
- bulk job queueing
- transcript chunking
- chunk-level summarization
- reduce-stage final summary
- action item extraction
- audit events
- idempotent replay before duplicate queue or audit writes

## Module Map

```text
app/
  service.py       summarization orchestration
  schemas.py       meeting, request, chunk, action, response, audit dataclasses
  policy.py        access and priority policy
  scheduler.py     bulk job queue model
  chunking.py      transcript chunking
  summarizer.py    map summaries, reduce summary, action extraction
  audit.py         terminal summarization events
tests/
  test_meeting_summarizer.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/enterprise-rag/labs/bp-28-meeting-summarizer/tests
```

Expected:

```text
Ran 7 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/meeting-summarizer/diagrams.html)
- [Blueprint BP-28](../../../../docs/blueprints/bp-28-meeting-summarizer.md)
