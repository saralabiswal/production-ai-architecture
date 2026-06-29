# Project Map

This repository has three related but distinct layers.

`docs/` is the source of truth for architecture knowledge. Every blueprint, pattern, and diagram lives here. If the book and a blueprint disagree, the blueprint is authoritative.

`examples/` is the runnable learning layer. Five production-shaped reference implementations let engineers read and run the architecture decisions described in the blueprints and book chapters.

`book/` is the manuscript layer. Chapters synthesize and reorganize the repository material into a narrative teaching path. The book does not fork the repository into a second source of truth.

The governing rule: 37 blueprints map into five runnable example families, not 37 separate applications. New implementation work fits under an existing example before a new one is created.

Repository IDs follow the convention in [ID Conventions](id-conventions.md):
`CH-xx` for book chapters, `BP-xx` for blueprints and labs, `REF-xx` for
reference implementations, and `PAT-xx` for patterns.

## Repository Layers

| Layer | Path | Purpose | Should Contain | Should Avoid |
| --- | --- | --- | --- | --- |
| Architecture blueprints | `docs/blueprints/` | One standalone architecture document per blueprint | Requirements, logical architecture, runtime flow, failure handling, security, evaluation | Runnable application source code |
| Pattern library | `docs/patterns/` | Reusable architecture patterns that appear across multiple blueprints | Pattern responsibilities, failure modes, metrics, examples that use the pattern | Blueprint-specific implementation detail |
| Diagram packages | `docs/diagrams/` | Mermaid and HTML diagram viewers for examples and labs | Logical, physical, runtime, and code-calling sequence views | Unlinked one-off diagrams |
| Raw design source | `docs/design/` | Imported source artifacts from original blueprint material | Original source files and archives | Hand-edited public-facing documents |
| Runnable examples | `examples/` | Production-shaped implementations engineers can read and run | Five broad example families and their labs | One top-level application per blueprint |
| Book manuscript | `book/` | Narrative chapters for future publishing | Chapters that synthesize docs and examples | Content that diverges from `docs/` and creates a second source of truth |
| Tools | `tools/` | Local repository utilities | HTML generation and maintenance scripts | Product code |

## Example Ownership Model

The project uses five broad runnable examples. Each example owns a family of production AI concerns. New implementation work fits under the most relevant family before a sixth example is considered.

| Example | Owns | Blueprint Coverage |
| --- | --- | --- |
| `examples/ai-gateway/` | Model access, routing, latency, cost, cache, fallback, rate limits, multi-region platform controls | `BP-16`, `BP-17`, `BP-18`, `BP-19`, `BP-20`, `BP-21`, `BP-22`, `BP-24`, `BP-26` |
| `examples/enterprise-rag/` | Retrieval, document ingestion, source permissions, citations, conflicting evidence, search, extraction | `BP-03`, `BP-07`, `BP-11`, `BP-14`, `BP-23`, `BP-25`, `BP-31` |
| `examples/agent-workflow/` | Bounded autonomy, planning, tool use, checkpoints, memory, action workflows, multi-agent execution | `BP-01`, `BP-02`, `BP-04`, `BP-08`, `BP-12`, `BP-13`, `BP-15`, `BP-27`, `BP-29`, `BP-30`, `BP-34`, `BP-35` |
| `examples/evaluation-harness/` | Golden sets, regression gates, judges, calibration, quality dashboards | Cross-cutting — supports all blueprints |
| `examples/governance-moderation/` | Safety policy, regulated workflows, review queues, escalation, audit, fairness, moderation | `BP-05`, `BP-09`, `BP-10`, `BP-32`, `BP-33`, `BP-37` |

Some blueprints touch more than one family. The owning example is where runnable code lives first. Secondary examples may reference the same pattern for related concerns.

## Lab Convention

Blueprint-specific runnable implementations live under their owning example:

```text
examples/<owning-example>/labs/<blueprint-id>-<short-slug>/
```

Example:

```text
examples/ai-gateway/labs/bp-16-latency-vs-quality/
```

Use a lab when the blueprint needs concrete code but does not justify a new top-level example. Create a new top-level example only when the blueprint introduces an implementation family that cannot be taught through the existing five.

Every lab with architecture diagrams must include the standard diagram package:

- `logical.md`
- `physical.md`
- `runtime-sequence.md`
- `code-calling-sequence.md`
- `diagrams.html`

The `diagrams.html` viewer must include an `About` tab that explains the architecture as a narrative and identifies the technical control points. Run `python3 tools/check_diagram_packages.py` before marking a lab complete.

## Documentation Convention

A mature blueprint links to:

- one or more reusable patterns in `docs/patterns/`
- one owning example under `examples/`
- one lab if it has runnable blueprint-specific code
- one diagram package if architecture diagrams exist
- one future book chapter

Use [Blueprint Implementation Matrix](blueprint-implementation-matrix.md) as the control table. It is the authoritative record of what has been built, what is in draft, and what remains.

## Book Relationship

The book uses a narrative order that reflects how production AI problems are actually encountered — not the repository folder order, which reflects implementation grouping.

| Book Part | What It Teaches | Source Material |
| --- | --- | --- |
| Part I: Foundations | The five control stages every production AI system requires and why | Core principles, architecture patterns, AI gateway, policy boundaries |
| Part II: RAG and Knowledge Systems | Retrieval as a distributed subsystem with its own permissions, freshness, and audit obligations | RAG, document Q&A, citations, search, extraction, conflicting sources |
| Part III: Agentic Systems | Bounded autonomy — how to let agents act without losing policy, state, and review control | Assistants, memory, coding agents, tool use, checkpoints, multi-agent workflows |
| Part IV: Platform Operations | The platform controls that keep AI systems reliable under real organizational load | Latency, quality, cost, caching, fallback, availability, capacity, multi-region |
| Part V: Governance and Regulated AI | AI systems where the model supplies evidence but a human or deterministic rule makes the final decision | Moderation, medical, legal, finance, hiring, review, audit, fairness |
| Part VI: Reference Implementations | Full walkthroughs of the five reference codebases | The five runnable examples and selected labs |

The book synthesizes the repository. `docs/blueprints/`, `docs/patterns/`, and `examples/` remain the working source of truth.
