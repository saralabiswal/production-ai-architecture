# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates the control flow. A production meeting summarizer needs stronger ingestion, privacy, scaling, retention, queueing, and quality controls.

Reference code sketch: [production_reference.py](production_reference.py)

## Ingestion and Scaling

- Ingest recordings, transcripts, chat, and calendar metadata.
- Use durable queues for bulk summarization.
- Partition workers by tenant, priority, and region.
- Apply backpressure when model or transcription capacity is saturated.

## Privacy and Access

- Enforce meeting membership, tenant, classification, and retention policy.
- Redact sensitive content where required.
- Keep summary access aligned with transcript access.
- Audit every read and generated artifact.

## Quality

- Preserve citations or time ranges for important decisions.
- Extract decisions, risks, blockers, and action items.
- Evaluate summary quality and action-item precision.

## Observability

- Track queue age, throughput, chunk count, summarization latency, failure rate, action extraction rate, and retry rate.
