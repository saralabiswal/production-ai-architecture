# Multi-modal Search Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small, dependency-light multi-modal search system for blueprint `BP-07`.

It is intentionally not only a vector search wrapper. The service owns a search control path around request policy, modality filters, metadata filters, scoring, access control, rank fusion, denied-result accounting, audit, and idempotent replay.

## What It Demonstrates

- text, image, audio, and video assets in one search contract
- image search through visual labels and optical character recognition text
- audio and video search through transcripts
- modality-specific filtering
- metadata filtering
- Access Control List group checks
- classification checks
- deterministic multi-signal score fusion
- denied-result counting without leaking restricted content
- audit events for answered, denied, and empty searches
- idempotent replay before duplicate audit writes

## Module Map

```text
app/
  service.py       search orchestration and control gates
  schemas.py       user, asset, query, hit, response, audit dataclasses
  index.py         in-memory multi-modal search index
  scoring.py       tokenization, field scoring, and hit shaping
  policy.py        request validation, metadata filters, access checks
  audit.py         in-memory terminal search audit events
tests/
  test_multimodal_search.py
```

## Recommended Code Reading Path

1. `tests/test_multimodal_search.py`: see the expected search scenarios.
2. `app/schemas.py`: understand users, assets, queries, hits, and audit events.
3. `app/service.py`: read `MultiModalSearchService.search()` from top to bottom.
4. `app/policy.py`: inspect request validation and access checks.
5. `app/index.py`: follow modality narrowing, metadata filters, scoring, access control, and sorting.
6. `app/scoring.py`: see how text, labels, optical character recognition, and transcript fields are fused.
7. `app/audit.py`: see terminal decision evidence.

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Code Calling Sequence](../../../../docs/diagrams/multimodal-search/code-calling-sequence.md)
- [HTML Diagram Viewer](../../../../docs/diagrams/multimodal-search/diagrams.html)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/enterprise-rag/labs/bp-07-multimodal-search/tests
```

Expected result:

```text
Ran 7 tests
OK
```

## Behavior Examples

Image retrieval:

- query asks for `gateway control plane`
- image asset matches through visual labels and optical character recognition text
- response explains the matched fields

Modality filtering:

- text and audio both mention `refund window`
- query requests only `audio`
- only the audio transcript result is returned

Access control:

- public launch document and executive launch video both match
- employee user can see only the public result
- response counts one denied matching asset without leaking restricted text

Fusion ranking:

- one asset matches in one field
- another asset matches visual labels and transcript
- the multi-signal asset ranks higher

Idempotent replay:

- repeated idempotency key returns the stored response
- audit event count does not increase

## Related Blueprint and Pattern

- [BP-07 Multi-modal Search](../../../../docs/blueprints/bp-07-multimodal-search.md)
- [Enterprise RAG Example](../../)
- [Diagram Package](../../../../docs/diagrams/multimodal-search/)

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
