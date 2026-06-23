# Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
sequenceDiagram
  autonumber
  participant Test as test_meeting_summarizer.py
  participant Req as SummarizeRequest
  participant Service as MeetingSummarizerService
  participant Policy as policy.py
  participant Scheduler as BatchScheduler
  participant Chunker as TranscriptChunker
  participant ChunkSummary as ChunkSummarizer
  participant Reducer as SummaryReducer
  participant Actions as ActionItemExtractor
  participant Audit as AuditLog
  Test->>Req: 01. SummarizeRequest(...)
  Test->>Service: 02. summarize(request)
  Service->>Service: 03. check idempotency cache
  Service->>Policy: 04. evaluate_request(request)
  Service->>Scheduler: 05. should_queue(request)
  Service->>Chunker: 06. chunk(transcript)
  Service->>ChunkSummary: 07. summarize(chunk)
  Service->>Reducer: 08. reduce(title, chunk_summaries)
  Service->>Actions: 09. extract(transcript)
  Service->>Audit: 10. write(...)
  Service-->>Test: 11. SummaryResponse
```
