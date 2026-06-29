# Legal Document Review Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [LegalDocumentReviewService.review()](app/service.py) and [test_legal_document_review.py](tests/test_legal_document_review.py).

## Mental Model

Legal document review is governed evidence preparation for counsel.

```text
Review request
  -> idempotency check
  -> access and counsel policy
  -> clause extraction
  -> playbook retrieval
  -> risk analysis
  -> counsel review packet
  -> audit
```

## Main Gates

1. **Access gate**: classification and groups are checked before extraction.
2. **Counsel gate**: final review cannot be bypassed.
3. **Risk gate**: findings are produced from approved playbook rules.
4. **Audit gate**: every terminal outcome is recorded.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main control flow |
| `policy.py` | Access and counsel-review policy |
| `clauses.py` | Clause extraction |
| `playbook.py` | Approved legal guidance |
| `risk.py` | Risk findings |
| `review.py` | Counsel review packet |
| `audit.py` | Evidence record |

## Learning Exercises

1. Add clause source offsets.
2. Add jurisdiction-specific playbook rules.
3. Add missing-clause checks.
4. Add reviewer outcomes.
5. Add legal hold and retention policy.
