# Evaluation Harness Runtime Sequence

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
  participant CI as CI or Developer
  participant H as Evaluation Harness
  participant D as Golden Dataset
  participant C as Candidate System
  participant Checks as Deterministic Checks
  participant J as Judge Adapter
  participant G as Release Gate

  CI->>H: Start evaluation run
  H->>D: Load golden cases
  loop Each evaluation case
    H->>C: Execute candidate(input)
    C-->>H: CandidateOutput
    H->>Checks: expected terms, citations, grounding, safety
    Checks-->>H: check results
    H->>J: optional judge(case, output)
    J-->>H: judge verdict or noop
  end
  H->>H: Aggregate pass rate, groundedness, violations
  H->>G: Apply gate thresholds
  alt Gate passed
    G-->>CI: release_allowed
  else Gate failed
    G-->>CI: release_blocked with failing cases
  end
```
