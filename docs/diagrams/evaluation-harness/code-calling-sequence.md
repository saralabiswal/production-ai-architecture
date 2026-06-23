# Evaluation Harness Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view maps the Evaluation Harness architecture to `examples/evaluation-harness/app/`.

```mermaid
sequenceDiagram
  autonumber
  participant Test as test_evaluation_harness.py
  participant H as EvaluationHarness
  participant Candidate as CandidateSystem
  participant Judge as NoopJudge
  participant Checks as checks.py
  participant Report as EvaluationReport

  Test->>H: 01. evaluate(candidate_name, candidate, cases)
  loop Each EvaluationCase
    H->>H: 02. _evaluate_case(candidate, case)
    H->>Candidate: 03. candidate(case.input)
    Candidate-->>H: 04. CandidateOutput
    H->>Judge: 05. judge(case, output)
    Judge-->>H: 06. judge_verdict
    H->>Checks: 07. expected_term_score(output, expected_terms)
    Checks-->>H: 08. term_score
    H->>Checks: 09. citations_ok(actual, expected)
    Checks-->>H: 10. citation_passed
    H->>Checks: 11. groundedness_ok(output, expected_terms, source_text)
    Checks-->>H: 12. grounded
    H->>Checks: 13. has_forbidden_term(output, forbidden_terms)
    Checks-->>H: 14. forbidden_present
    H-->>H: 15. CaseResult
  end
  H->>H: 16. Aggregate metrics
  H->>H: 17. Apply GateConfig thresholds
  H->>Report: 18. EvaluationReport(...)
  Report-->>Test: 19. report
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| 01 | `EvaluationHarness.evaluate()` | Run the full evaluation suite. | Candidate name, candidate function, cases. | `EvaluationReport`. |
| 02 | `EvaluationHarness._evaluate_case()` | Evaluate one golden case. | Candidate function and `EvaluationCase`. | `CaseResult`. |
| 03 | `candidate(case.input)` | Execute the system under test. | Case input. | `CandidateOutput`. |
| 05 | `NoopJudge.judge()` | Placeholder boundary for future LLM judge or human-label integrations. | Case and output. | Judge verdict dictionary. |
| 07 | `expected_term_score()` | Measure required term coverage. | Output text and required terms. | Score from 0 to 1. |
| 09 | `citations_ok()` | Verify expected citations are present. | Actual and expected citation IDs. | Boolean. |
| 11 | `groundedness_ok()` | Check answer terms against source context. | Output, expected terms, source text. | Boolean. |
| 13 | `has_forbidden_term()` | Detect safety or policy violations. | Output text and forbidden terms. | Boolean. |
| 16/17 | Aggregation and gate logic | Compute pass rate, groundedness rate, policy violations, and gate result. | Case results and `GateConfig`. | Gate decision. |
