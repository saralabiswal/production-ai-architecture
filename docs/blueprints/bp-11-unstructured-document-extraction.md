# BP-11 Design an AI-powered Data Extraction Pipeline from Unstructured Documents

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
| ID | BP-11 |
| Area | RAG |
| Difficulty | Medium |
| Source | `T07a_Technical_Architecture_Blueprints_All15.html` |
| Status | Draft |

## Executive Summary

An AI-powered data extraction pipeline turns unstructured documents such as invoices, contracts, receipts, forms, scans, and email attachments into validated structured records.

The production challenge is not only extracting text. The system must enforce source access, parse document layout, run Optical Character Recognition when needed, classify document type, extract schema-specific fields, validate confidence and business rules, route uncertain records to human review, and audit the result.

Core principle:

> Extraction is a governed pipeline. Models produce candidate fields; validation and review decide whether the structured record is trusted.

## Problem Definition

The system must accept a document and target schema, extract structured data, validate the result, and return either an accepted record or a review packet.

The design must handle:

- source permissions and data classification
- multiple document formats and scans
- Optical Character Recognition
- document type classification
- schema-specific field extraction
- required-field validation
- confidence thresholds
- cross-field business rules
- human review for exceptions
- audit and replay

## Core Requirements

### Functional Requirements

- Accept extraction requests with source document metadata, target schema, caller groups, allowed classifications, and idempotency key.
- Enforce schema allowlist and document access before parsing.
- Parse raw text or use Optical Character Recognition for scanned documents.
- Classify document type and compare it with requested schema.
- Extract structured fields with confidence and evidence text.
- Validate required fields and confidence thresholds.
- Route missing, low-confidence, empty, or mismatched extractions to review.
- Write audit events with status, target schema, field names, and reason codes.
- Replay duplicate idempotency keys without duplicate review packets or audit writes.

### Non-Functional Requirements

- Keep parsing, extraction, validation, and review as separate replaceable boundaries.
- Preserve source lineage and schema version.
- Store evidence for every extracted field.
- Avoid writing raw sensitive document content into audit.
- Support confidence calibration from reviewer outcomes.
- Support reprocessing when parser, model, schema, or source version changes.

## Logical Architecture

[Logical architecture diagram](../diagrams/unstructured-document-extraction/logical.md)

```text
Extraction request
  -> Extraction service
  -> Idempotency check
  -> Access and schema policy
  -> Parser and Optical Character Recognition boundary
  -> Document type classifier
  -> Schema field extractor
  -> Schema and confidence validator
  -> Human review queue if needed
  -> Audit
  -> Stable extraction response
```

## Technical Architecture

[Physical architecture diagram](../diagrams/unstructured-document-extraction/physical.md)

| Component | Responsibility |
| --- | --- |
| Enterprise Sources | Upload portals, email inboxes, object storage, enterprise drives, partner feeds |
| Ingestion Service | Fetches files, computes checksum, stores metadata, and records source lineage |
| Permission Service | Enforces tenant, group, classification, and source repository permissions |
| Parser/OCR/Layout Service | Extracts text, tables, layout blocks, page numbers, and coordinates |
| Document Classifier | Detects invoice, contract, receipt, form, statement, or unknown type |
| Schema Extraction Model | Extracts fields for a versioned schema |
| Validation Engine | Checks required fields, data types, confidence, totals, dates, and business rules |
| Human Review Queue | Handles incomplete or uncertain records |
| Structured Record Store | Stores accepted extracted records |
| Audit Store | Records terminal status, schema, versions, reason codes, and trace ID |
| Metrics and Traces | Tracks latency, confidence, review rate, and provider failures |

## Runtime Flow

[Runtime sequence diagram](../diagrams/unstructured-document-extraction/runtime-sequence.md)

1. Client submits an extraction request.
2. Service checks idempotency key.
3. Policy validates target schema, document classification, and Access Control List groups.
4. Parser extracts raw text or Optical Character Recognition text.
5. Classifier detects document type.
6. Field extractor extracts schema-specific fields.
7. Validator checks schema match, required fields, and confidence thresholds.
8. If validation fails, service creates a review packet.
9. Audit event records terminal evidence.
10. Service returns `extracted`, `needs_review`, or `policy_denied`.

## Data Model

### Source Document

```json
{
  "doc_id": "doc_1",
  "title": "Invoice INV-100",
  "source_uri": "sharepoint://docs/doc_1",
  "content_type": "application/pdf",
  "classification": "internal",
  "acl_groups": ["finance"],
  "metadata": {
    "ocr_text": "Invoice Vendor: ScanCo. Invoice Number: INV-200."
  }
}
```

### Extraction Request

```json
{
  "request_id": "req_123",
  "target_schema": "invoice",
  "requester_groups": ["finance"],
  "allowed_classifications": ["internal"],
  "idempotency_key": "idem_123",
  "min_confidence": 0.75
}
```

### Extracted Field

```json
{
  "name": "invoice_total",
  "value": "1250.00",
  "confidence": 0.96,
  "evidence": "Total: $1250.00"
}
```

### Extraction Result

```json
{
  "status": "needs_review",
  "document_type": "invoice",
  "fields": ["vendor", "invoice_number", "invoice_total"],
  "reason_codes": ["missing_due_date"],
  "review_packet_id": "review_1",
  "audit_event_id": "audit_1"
}
```

## API and Event Contracts

### Extraction API

```http
POST /v1/documents/extract
Authorization: Bearer <token>
Idempotency-Key: idem_123
Content-Type: application/json
```

```json
{
  "source_uri": "sharepoint://docs/invoice-100.pdf",
  "target_schema": "invoice",
  "min_confidence": 0.75
}
```

### Audit Event

```json
{
  "event_id": "audit_1",
  "request_id": "req_123",
  "doc_id": "doc_1",
  "status": "extracted",
  "target_schema": "invoice",
  "field_names": ["vendor", "invoice_number", "invoice_total", "due_date"],
  "reason_codes": []
}
```

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Duplicate idempotency key | Return stored result without duplicate review or audit |
| Unsupported schema | Return `policy_denied` before parsing |
| Access denied | Return `policy_denied` before parsing |
| Empty document text | Route to review |
| OCR failure | Route to review with parser failure reason |
| Document type mismatch | Route to review |
| Missing required field | Route to review |
| Low confidence field | Route to review |
| Review queue failure | Alert operations and avoid false acceptance |
| Audit failure | Alert operations and preserve trace context |

## Security, Privacy, and Policy

Production controls should include:

- source permission checks before parsing
- classification-aware downstream storage
- tenant isolation
- encrypted document and extracted-record stores
- field-level evidence without unnecessary raw content in audit
- retention and deletion controls
- schema and model version governance
- human review access controls

## Observability

Track:

- extraction volume by schema
- parser latency and failure rate
- OCR usage and failure rate
- document type mismatch rate
- missing-field rate
- low-confidence rate
- review queue age
- reviewer correction rate
- accepted record rate
- audit failure rate
- model/schema version performance

## Reference Implementation Shape

The runnable reference lab lives in [examples/enterprise-rag/labs/bp-11-unstructured-document-extraction](../../examples/enterprise-rag/labs/bp-11-unstructured-document-extraction/).

```text
examples/enterprise-rag/labs/bp-11-unstructured-document-extraction/
  README.md                 quick start, behavior examples, run/test commands
  IMPLEMENTATION_GUIDE.md   code navigation path and calling sequence
  PRODUCTION_HARDENING.md   production options and trade-offs
  production_reference.py   commented production contracts
  app/
    service.py              extraction orchestration and gates
    schemas.py              document, request, field, validation, review, response dataclasses
    policy.py               schema and access policy
    parsing.py              raw text and OCR parsing boundary
    classifier.py           document type detection
    extractor.py            schema-specific extraction
    validation.py           required-field and confidence validation
    review.py               human review queue
    audit.py                terminal audit events
  tests/
    test_unstructured_document_extraction.py
```

Recommended code reading path:

1. `tests/test_unstructured_document_extraction.py`: read behavior expectations first.
2. `app/schemas.py`: understand source, request, field, review, and response contracts.
3. `app/service.py`: read `UnstructuredDocumentExtractionService.extract()` from top to bottom.
4. `app/policy.py`: inspect schema and access gates.
5. `app/parsing.py`, `app/classifier.py`, and `app/extractor.py`: see parse, classify, extract.
6. `app/validation.py`: see quality gates.
7. `app/review.py` and `app/audit.py`: see exception handling and evidence.

## Design Trade-Offs

| Decision | Option A | Option B | Recommendation |
| --- | --- | --- | --- |
| Parsing | Extract inside model prompt | Dedicated parser/OCR boundary | Keep parsing separate |
| Extraction | One generic extractor | Schema-specific extractors | Use schema-specific extraction |
| Acceptance | Accept every model output | Validate required fields and confidence | Validate before acceptance |
| Review | Manual all records | Review only exceptions | Route low-confidence and incomplete records |
| Evidence | Store value only | Store value, confidence, and evidence | Store evidence for audit |
| Retry | Reprocess every retry | Idempotent stored result | Use idempotency |

## Production Hardening Checklist

- Source permissions are enforced before parsing.
- OCR and parser versions are recorded.
- Schema definitions are versioned.
- Extracted fields include confidence and evidence.
- Required-field and cross-field validation runs before acceptance.
- Review queue captures low-confidence and incomplete records.
- Reviewer corrections feed confidence calibration.
- Audit avoids unnecessary raw document content.
- Reprocessing is supported after schema, model, or parser changes.

## Related Material

- [Unstructured Document Extraction Lab](../../examples/enterprise-rag/labs/bp-11-unstructured-document-extraction/)
- [Unstructured Document Extraction Diagram Package](../diagrams/unstructured-document-extraction/)
- [Enterprise RAG Example](../../examples/enterprise-rag/)
