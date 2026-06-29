# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates the control flow for AI-powered extraction from unstructured documents. A production system needs stronger controls around ingestion, parsing, Optical Character Recognition, layout extraction, schema validation, confidence calibration, human review, data quality, audit, and replay.

Reference code sketch: [production_reference.py](production_reference.py)

## Ingestion and Parsing

- Support PDF, images, email attachments, office documents, scanned files, and partner feeds.
- Track source URI, checksum, file version, ingestion timestamp, classification, and permissions.
- Use Optical Character Recognition for scanned or image-only documents.
- Preserve page, bounding-box, table, and reading-order metadata.
- Use provider adapters behind the parser boundary when cloud document AI is appropriate. This lab includes optional AWS Textract and OCI Document Understanding examples under `app/providers/`.
- Keep provider-specific response shapes out of the core service by normalizing them into the lab's parsed-document contract.

## Extraction

- Use schema-specific extraction prompts or document AI processors.
- Keep schema definitions versioned.
- Separate document classification from field extraction.
- Support line-item extraction for invoices, receipts, statements, and forms.
- Store confidence, evidence text, page, and bounding box for every field.

## Validation

- Validate required fields, data types, dates, currency formats, totals, and cross-field consistency.
- Route missing or low-confidence fields to review.
- Add duplicate detection by source checksum and document identifiers.
- Calibrate confidence thresholds against reviewer outcomes.

## Human Review

- Create compact review packets with fields, evidence, page references, and reason codes.
- Support reviewer correction, approval, rejection, and escalation.
- Feed corrections back into extraction evaluation.

## Security and Privacy

- Enforce source permissions before parsing or extraction.
- Minimize raw document content in audit.
- Encrypt extracted records and review packets.
- Apply retention and deletion policies.
- Keep tenant and classification boundaries in every downstream store.

## Observability

- Track extraction success rate, review rate, missing-field rate, low-confidence rate, OCR failure rate, parser failure rate, and reviewer correction rate.
- Monitor latency by parser, OCR, extraction model, validation, and review queue.
- Alert on schema drift, provider failures, and sudden confidence changes.
- Measure provider call volume, throttling, retry rate, parse latency, and empty-text rate separately for AWS, OCI, or any other parser backend.
