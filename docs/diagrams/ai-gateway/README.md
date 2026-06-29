# AI Gateway Diagrams

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This package supports blueprint `BP-24` and the reusable AI gateway pattern.

## Views

- [HTML verifier](diagrams.html)
- About tab inside the HTML verifier
- [Logical Architecture](logical.md)
- [Physical Architecture](physical.md)
- [Runtime Sequence](runtime-sequence.md)
- [Code Calling Sequence](code-calling-sequence.md)

## How To Read These Diagrams

Start with the logical view to understand responsibilities, then use the physical view to map those responsibilities to deployable components. Use the runtime sequence to see how one request passes through auth, policy, budget, routing, cache, provider execution, validation, audit, and response handling. Use the code calling sequence to connect those architecture steps to concrete methods in the MVP implementation.
