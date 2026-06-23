# Diagram Package Template

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Copy this folder when creating diagrams for a new architecture scenario.

This package is mandatory for labs that include architecture diagrams. The browser viewer must include an `About` tab so readers understand the problem, the control points, and how to read the technical views before looking at the Mermaid diagrams.

Required files:

- `README.md`
- `logical.md`
- `physical.md`
- `runtime-sequence.md`
- `code-calling-sequence.md`
- `diagrams.html`

## Naming

Use the same slug as the blueprint or pattern:

```text
docs/diagrams/<scenario-slug>/
```

Examples:

```text
docs/diagrams/ai-gateway/
docs/diagrams/enterprise-rag/
docs/diagrams/agent-workflow/
```

## Standard Views

- Logical: responsibility and control flow.
- Physical: deployable services, stores, providers, and operations.
- Runtime sequence: one request moving through the system.
- Code calling sequence: actual implementation call path with numbered method steps.
- About tab: storytelling explanation of what the architecture solves, with technical control points.
- HTML verifier: browser-readable tabbed rendering for visual review.

## Quality Bar

- Keep diagrams readable on a laptop screen.
- Prefer grouped lanes over many crossing edges.
- Avoid rendering hidden Mermaid diagrams on page load; render active tabs only.
- Add sequence numbers to runtime diagrams.
- Add numbered method labels to code calling sequence diagrams.
- Add a method table with purpose, input, and output when runnable code exists.
- Add an About tab that explains the architecture in technical storytelling style.
- Add short read notes so the diagram teaches the architecture.

Before finishing a lab, run:

```bash
python3 tools/check_diagram_packages.py
```
