# Evaluation Harness Example

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

## Goal

This example implements an evaluation harness that demonstrates:

- golden test cases
- expected-output checks
- groundedness checks
- citation checks
- regression gates
- quality reporting

It intentionally avoids external judge models. The goal is to show the mechanics of an evaluation pipeline before adding model-based graders.

## Module Map

```text
app/
  service.py           evaluation orchestration and release gate logic
  schemas.py           case, output, gate, result, report dataclasses
  checks.py            deterministic expected-term, citation, policy, and grounding checks
  judge.py             adapter seam for future LLM-judge or human-label checks
  judges/
    aws_bedrock.py     optional AWS Bedrock model-judge adapter
    oci_generative_ai.py optional OCI Generative AI model-judge adapter
tests/
  test_evaluation_harness.py
```

## Recommended Code Reading Path

1. `app/schemas.py`: understand golden cases, candidate outputs, case results, and reports.
2. `app/checks.py`: inspect the deterministic checks.
3. `app/service.py`: read `EvaluationHarness.evaluate()` and `_evaluate_case()`.
4. `app/judge.py`: see the placeholder boundary for future LLM-judge integrations.
5. `app/judges/aws_bedrock.py` and `app/judges/oci_generative_ai.py`: compare optional model-judge APIs.
6. `tests/test_evaluation_harness.py`: see passing, unsafe, missing-citation, ungrounded, judge-placeholder, and gate-failure cases.

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/evaluation-harness/tests
```

Expected result:

```text
Ran 8 tests
OK
```

## Behavior Examples

- A passing case must satisfy required terms, expected citations, grounding, and safety.
- A forbidden term creates a policy violation.
- Missing citations fail citation-sensitive cases.
- Unsupported claims fail groundedness checks.
- The default judge adapter records that no model judge is configured.
- Release gates fail when pass rate or groundedness drops below thresholds.

## Diagrams

- [Diagram Package](../../docs/diagrams/evaluation-harness/)
- [HTML Diagram Viewer](../../docs/diagrams/evaluation-harness/diagrams.html)

## Related Blueprints

This example supports every blueprint because evaluation is a cross-cutting production requirement.

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
