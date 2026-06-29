# Unstructured Document Extraction Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small, dependency-light extraction pipeline for blueprint `BP-11`.

It is intentionally not a real OCR or document AI integration. The service owns the production control path around request policy, parsing/OCR boundary, document classification, schema extraction, validation, confidence gates, review packets, audit, and idempotent replay.

## What It Demonstrates

- document access policy before parsing
- schema allowlist validation
- raw-text parsing and simulated Optical Character Recognition text
- document type classification
- schema-specific field extraction
- required-field validation
- confidence threshold validation
- human review routing for incomplete or uncertain extraction
- audit events for extracted, review, and denied outcomes
- idempotent replay before duplicate review packets or audit writes
- optional AWS Textract and OCI Document Understanding reference adapters

## Module Map

```text
app/
  service.py       extraction orchestration and control gates
  schemas.py       document, request, field, validation, review, response, audit dataclasses
  policy.py        schema, classification, and Access Control List checks
  parsing.py       raw text and simulated OCR parsing boundary
  classifier.py    deterministic document type classifier
  extractor.py     schema-specific field extraction
  validation.py    required-field and confidence checks
  review.py        in-memory extraction review queue
  audit.py         in-memory terminal extraction audit events
  providers/
    aws_textract.py                 AWS Textract AnalyzeDocument request shape
    oci_document_understanding.py   OCI Document Understanding analyze request shape
tests/
  test_unstructured_document_extraction.py
  test_cloud_document_providers.py
```

## Recommended Code Reading Path

1. `tests/test_unstructured_document_extraction.py`: see the expected extraction scenarios.
2. `app/schemas.py`: understand document, request, parsed text, fields, review packets, and response objects.
3. `app/service.py`: read `UnstructuredDocumentExtractionService.extract()` from top to bottom.
4. `app/policy.py`: inspect access and schema policy.
5. `app/parsing.py`: see raw text and simulated Optical Character Recognition behavior.
6. `app/classifier.py`: see document type detection.
7. `app/extractor.py`: inspect schema-specific field extraction.
8. `app/validation.py`: see required-field and confidence gates.
9. `app/review.py` and `app/audit.py`: see review packets and terminal evidence.
10. `app/providers/aws_textract.py` and `app/providers/oci_document_understanding.py`: compare how real cloud document APIs would replace the local parser boundary.
11. `tests/test_cloud_document_providers.py`: see the cloud request shapes tested with fake clients.

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Code Calling Sequence](../../../../docs/diagrams/unstructured-document-extraction/code-calling-sequence.md)
- [HTML Diagram Viewer](../../../../docs/diagrams/unstructured-document-extraction/diagrams.html)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/enterprise-rag/labs/bp-11-unstructured-document-extraction/tests
```

Expected result:

```text
Ran 9 tests
OK
```

## Behavior Examples

Invoice extraction:

- vendor, invoice number, total, and due date are extracted
- result status is `extracted`

Scanned invoice:

- raw text is empty
- simulated OCR text is used from metadata
- response includes reason code `ocr_text_used`

Missing field:

- due date is missing
- result status is `needs_review`
- review packet is created

Low confidence:

- ambiguous total text lowers confidence
- result routes to review

Access denied:

- restricted document is not allowed for the caller
- result is `policy_denied`
- no parsing or review packet is needed

Idempotent replay:

- repeated idempotency key returns the stored response
- review packet and audit event are not duplicated

Cloud parser references:

- AWS path shows `Textract.analyze_document()` with document bytes plus form/table feature types.
- OCI path shows `AIServiceDocumentClient.analyze_document()` with inline base64 document content and text-extraction features.
- Both adapters normalize provider output back into the lab's `ParsedDocument` contract.

## Related Blueprint and Pattern

- [BP-11 Unstructured Document Extraction](../../../../docs/blueprints/bp-11-unstructured-document-extraction.md)
- [Enterprise RAG Example](../../)
- [Diagram Package](../../../../docs/diagrams/unstructured-document-extraction/)

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
