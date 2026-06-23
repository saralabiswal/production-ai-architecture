# Production AI Architecture Blueprints

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

A practical knowledge-sharing repository for designing production-grade AI systems.

This project organizes reusable architecture blueprints, implementation patterns, and runnable examples for systems that use LLMs, retrieval, agents, AI gateways, evaluation pipelines, governance controls, and platform operations.

## What This Repo Is

This is intended to become both:

- a GitHub knowledge base for engineers, architects, and technical leaders
- a foundation for a future book on production AI system architecture

The core thesis is simple:

> Production AI systems are distributed systems with model calls inside them. AI proposes, deterministic services enforce, policy gates risk, observability proves behavior, and evaluation keeps quality from drifting.

## Repository Map

```text
docs/
  blueprints/       Individual architecture blueprint notes
  patterns/         Reusable architecture patterns across blueprints
  templates/        Authoring templates for new blueprints and examples
  design/           Source HTML design artifacts
  project-map.md    How docs, examples, labs, and book structure fit together
  blueprint-implementation-matrix.md
                    Mapping from all 37 blueprints to patterns and examples

examples/
  ai-gateway/       LLM routing, budgets, caching, audit, fallback
  enterprise-rag/   Retrieval, citations, permissions, freshness
  agent-workflow/   Planning, tools, checkpoints, review
  evaluation-harness/
                    Regression, golden sets, LLM-judge calibration
  governance-moderation/
                    Policy, safety, escalation, audit

book/
  outline.md        Future book structure and chapter map
```

## Blueprint Catalog

The repo currently tracks 37 blueprint topics:

- 15 application-focused architecture blueprints from `T07a`
- 22 platform, operations, and advanced-scale blueprints from `T07b`

Start with the full catalog:

- [Project Map](docs/project-map.md)
- [Blueprint Implementation Matrix](docs/blueprint-implementation-matrix.md)
- [Blueprint Index](docs/blueprints/README.md)
- [Learning Path](docs/learning-path.md)
- [Core Architecture Patterns](docs/architecture-patterns.md)

## Recommended Reading Order

1. Core production AI platform patterns
2. RAG and knowledge systems
3. Agentic systems
4. Real-time and event-driven AI
5. Governance-heavy and regulated AI

See [Learning Path](docs/learning-path.md) for the detailed sequence.

## Local HTML Reading Copies

For browser-based reading, generate local `.html` copies next to every Markdown file:

```bash
python3 tools/generate_reading_html.py
```

Examples:

- `README.md` generates `README.html`
- `docs/learning-path.md` generates `docs/learning-path.html`
- `docs/blueprints/07-24-ai-gateway-proxy.md` generates `docs/blueprints/07-24-ai-gateway-proxy.html`

These generated files are ignored by Git. Existing diagram verifier and demo HTML files remain explicitly visible to Git.

## Reference Implementations

The first code samples should be broad reference implementations rather than 37 separate applications:

1. AI gateway / proxy
2. Enterprise RAG system
3. Agent workflow system
4. Evaluation harness
5. Governance and moderation pipeline

Each example should be small enough to understand, but realistic enough to demonstrate production concerns such as idempotency, tracing, policy checks, fallbacks, latency budgets, and evaluation gates.

Blueprint-specific runnable labs live under the broad example that owns the pattern. For example, latency-quality routing for `7.16` lives under `examples/ai-gateway/labs/`.

Use the [Project Map](docs/project-map.md) and [Blueprint Implementation Matrix](docs/blueprint-implementation-matrix.md) before adding new implementation folders. The default rule is: add a lab under an existing example unless the work introduces a genuinely new implementation family.

For labs with architecture diagrams, the diagram viewer must include an `About` tab plus logical, physical, runtime, and code-calling views. Validate the requirement with:

```bash
python3 tools/check_diagram_packages.py
```

## Publishing Roadmap

1. Convert the imported HTML blueprints into Markdown notes.
2. Extract reusable architecture patterns.
3. Build the reference implementations.
4. Add diagrams and review checklists.
5. Publish as a GitHub knowledge repo.
6. Expand the best material into a book manuscript.

## License

This repository uses a dual-license model:

- Documentation, diagrams, learning materials, and book content: `CC BY 4.0`
- Code samples, scripts, tests, and software examples: `Apache-2.0`

See [LICENSE.md](LICENSE.md) for details.
