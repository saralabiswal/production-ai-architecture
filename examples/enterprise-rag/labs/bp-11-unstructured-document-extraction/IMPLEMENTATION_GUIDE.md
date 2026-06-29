# Unstructured Document Extraction Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the Unstructured Document Extraction lab as an implementation, not just as a runnable demo.

Use it with:

- [README.md](README.md) for quick start and behavior examples
- [Code Calling Sequence](../../../../docs/diagrams/unstructured-document-extraction/code-calling-sequence.md) for the numbered runtime flow
- [UnstructuredDocumentExtractionService.extract()](app/service.py) as the main code path
- [test_unstructured_document_extraction.py](tests/test_unstructured_document_extraction.py) as executable proof of behavior
- [test_cloud_document_providers.py](tests/test_cloud_document_providers.py) as executable proof of the optional AWS/OCI request shapes

## Mental Model

Unstructured document extraction turns messy files into trusted structured records.

The extraction model is only one part of the system. A production pipeline also needs source access checks, parsing, Optical Character Recognition, document classification, schema-specific extraction, validation, confidence thresholds, human review, audit, and idempotency.

Main idea:

```text
Extraction request
  -> idempotency check
  -> access and schema policy
  -> parsing / Optical Character Recognition
  -> document type classification
  -> field extraction
  -> schema and confidence validation
  -> review if uncertain
  -> audit
  -> stable response
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [tests/test_unstructured_document_extraction.py](tests/test_unstructured_document_extraction.py) | Executable extraction scenarios | You want the fastest behavior overview. |
| [app/schemas.py](app/schemas.py) | Document, request, field, validation, review, response, and audit contracts | You want the data shapes. |
| [app/service.py](app/service.py) | Main orchestrator | You want the architecture in executable form. |
| [app/policy.py](app/policy.py) | Schema, classification, and Access Control List policy | You want the first safety gate. |
| [app/parsing.py](app/parsing.py) | Raw text and simulated OCR boundary | You want document parsing behavior. |
| [app/classifier.py](app/classifier.py) | Document type detection | You want extraction routing. |
| [app/extractor.py](app/extractor.py) | Schema-specific field extraction | You want field extraction behavior. |
| [app/validation.py](app/validation.py) | Required-field and confidence validation | You want quality gates. |
| [app/review.py](app/review.py) | Human review packet queue | You want exception handling. |
| [app/audit.py](app/audit.py) | Terminal audit trail | You want evidence records. |
| [app/providers/aws_textract.py](app/providers/aws_textract.py) | Optional AWS Textract parser boundary | You want to see the real `analyze_document()` request shape. |
| [app/providers/oci_document_understanding.py](app/providers/oci_document_understanding.py) | Optional OCI Document Understanding parser boundary | You want to see the real `analyze_document()` model tree. |
| [tests/test_cloud_document_providers.py](tests/test_cloud_document_providers.py) | Fake-client tests for cloud adapters | You want to verify cloud code without credentials. |

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `SourceDocument(...)` in tests | Builds source document, access groups, classification, raw text, and OCR metadata. | Extraction starts with source metadata, not only text. |
| 02 | `ExtractionRequest(...)` | Builds target schema, caller groups, allowed classifications, and idempotency key. | The request tells the pipeline what is allowed. |
| 03 | `extract()` | Main method; read top to bottom. | This is the executable architecture flow. |
| 04 | `evaluate_request()` | Blocks unsupported schema or access violations. | Policy runs before parsing. |
| 05 | `parse()` | Uses raw text or simulated Optical Character Recognition text. | Parsing is a replaceable production boundary. |
| 06 | `classify()` | Detects invoice, contract, receipt, or unknown. | Classification validates routing. |
| 07 | `extract()` in `SchemaFieldExtractor` | Extracts schema-specific fields. | Extraction should be schema-aware. |
| 08 | `validate_extraction()` | Checks required fields and confidence. | Quality gates decide auto-accept vs review. |
| 09 | `review_queue.add()` | Creates a review packet for exceptions. | Humans handle low-confidence or incomplete records. |
| 10 | `audit.write()` | Records terminal evidence. | Extraction pipelines need traceability. |
| 11 | `AwsTextractDocumentParser.parse_bytes()` | Builds an AWS Textract request, calls `analyze_document()`, and normalizes LINE blocks. | This is where a production OCR/layout provider can replace the local parser. |
| 12 | `OciDocumentUnderstandingParser.parse_bytes()` | Builds OCI `AnalyzeDocumentDetails`, calls `analyze_document()`, and normalizes page lines. | This shows the same boundary using OCI SDK models. |

## Main Method

Read [UnstructuredDocumentExtractionService.extract()](app/service.py) in one sitting.

It has four control gates:

1. **Idempotency gate**: repeated keys return stored results.
2. **Access/schema gate**: unsupported or unauthorized requests stop early.
3. **Validation gate**: missing fields, schema mismatch, low confidence, and empty text route to review.
4. **Audit gate**: every terminal response is recorded.

## Learning Exercises

1. Add a table extractor for line items.
2. Add page numbers and bounding boxes to `ExtractedField`.
3. Add a second-pass LLM repair step for low-confidence fields.
4. Add reviewer resolution outcomes.
5. Add provider adapters for AWS Textract, OCI Document Understanding, or another document AI service.
6. Wire one provider behind configuration while keeping fake-client tests for local development.
