# Contributing

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This repository is designed to grow as a professional knowledge base. Contributions should improve clarity, correctness, practical usefulness, or runnable examples.

## Contribution Types

- Improve an existing blueprint explanation.
- Add implementation notes to a reusable pattern.
- Add or improve a reference implementation.
- Add diagrams, checklists, or design-review prompts.
- Fix technical inaccuracies.
- Add tests to example code.

## Writing Standards

Use a direct engineering style:

- State assumptions explicitly.
- Separate AI responsibilities from deterministic responsibilities.
- Include failure modes, security controls, observability, and evaluation.
- Prefer concrete contracts, schemas, and flows over abstract discussion.
- Avoid vendor lock-in unless the topic specifically requires a vendor-specific example.

## Blueprint Standard

Each blueprint should follow the shared template in:

[Blueprint Template](docs/templates/blueprint-template.md)

## Example Standard

Each example should include:

- README with purpose and architecture
- minimal runnable code
- configuration example
- tests or smoke checks
- notes on production hardening

## Review Checklist

Before merging a contribution, check:

- Is the architecture realistic for production?
- Are the security and policy boundaries clear?
- Are failure and degraded states explicit?
- Is observability covered?
- Are evaluation metrics measurable?
- Does the contribution fit the existing structure?

## Contribution Licensing

Unless explicitly stated otherwise, contributions are submitted under the same license terms as the files being modified:

- documentation, diagrams, learning materials, and book content: CC BY 4.0
- code samples, scripts, tests, and software examples: Apache License 2.0
