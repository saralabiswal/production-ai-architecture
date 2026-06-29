# Latency Quality Router Diagrams

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This package supports `examples/ai-gateway/labs/bp-16-latency-vs-quality` and blueprint `BP-16`.

## Views

- [Logical View](logical.md): responsibility flow for task profile, budget, routing, quality, and fallback.
- [Physical View](physical.md): deployable services, stores, providers, and operations.
- [Runtime Sequence](runtime-sequence.md): one request through the router.
- [Code Calling Sequence](code-calling-sequence.md): concrete MVP method call path.
- [HTML Diagram Viewer](diagrams.html): browser-friendly Mermaid viewer.

## Reading Order

Start with the logical view to understand the control responsibilities. Use the runtime sequence to inspect one request. Use the code calling sequence while reading `examples/ai-gateway/labs/bp-16-latency-vs-quality/app/service.py`.
