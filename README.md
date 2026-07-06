# Production AI Architecture

**Blueprints for Agentic Systems, Governed Pipelines, and Accountable AI at Scale**

A systems architecture guide for building AI gateways, Enterprise RAG, agent workflows, evaluation harnesses, and governance pipelines that can survive production.

---

| | |
|---|---|
| **Author** | Sarala Biswal |
| **LinkedIn** | [linkedin.com/in/saralabiswal](https://www.linkedin.com/in/saralabiswal) |
| **GitHub** | [github.com/saralabiswal](https://github.com/saralabiswal) |
| **Amazon Book** | *[Production AI Architecture](https://www.amazon.com/dp/B0H7P2R48Y)* |

---

## What This Is

Production AI systems fail in predictable ways. The model is usually not the problem. The missing controls are.

This repository contains the architecture blueprints, reference implementations, and runnable labs for *Production AI Architecture*. It covers the five system families that appear in every serious AI deployment — gateways, retrieval systems, agentic workflows, evaluation pipelines, and governance infrastructure — and shows how the same seven-question control structure applies to all of them:

1. Who is making the request?
2. What is the request allowed to do?
3. What evidence or state may the system use?
4. Which model, tool, or workflow may execute?
5. What must be validated before the result leaves the system?
6. What terminal state should the caller receive?
7. What audit record proves the decision later?

The central thesis:

> Production AI systems are distributed systems with model calls inside them. AI proposes. Deterministic services enforce. Policy gates risk. Observability proves behavior. Evaluation keeps quality from drifting.

---

## Repository Structure

```text
examples/
  ai-gateway/             LLM routing, policy, budget, cache, fallback, audit
  enterprise-rag/         Retrieval with permissions, citations, freshness, conflicts
  agent-workflow/         Planning, tool contracts, checkpoints, human review
  evaluation-harness/     Golden cases, deterministic checks, release gates, judge calibration
  governance-moderation/  Classifier signals, policy actions, review queues, appeals, audit

docs/
  blueprints/             37 architecture blueprint documents
  patterns/               8 cross-cutting pattern documents
  diagrams/               Full diagram packages per blueprint
  templates/              Authoring templates for new blueprints and examples
  project-map.md          How docs, examples, labs, and book structure fit together
  blueprint-implementation-matrix.md
                          Mapping from all 37 blueprints to reference examples and labs
  learning-path.md        Recommended reading sequence
  architecture-patterns.md
                          Core reusable patterns across all system families

LICENSES/
  Apache-2.0.txt          Canonical license text for code
  CC-BY-4.0.txt           Canonical license text for documentation

tools/
  generate_reading_html.py
                          Builds local browser-readable Markdown copies
  check_diagram_packages.py
                          Validates diagram package structure
```

Local authoring and source-import material, including `book/` and `docs/design/`, is intentionally excluded from Git. Public repository content should live under `docs/`, `examples/`, `tools/`, and `LICENSES/`.

---

## Five Reference Implementations

Each implementation is intentionally small. The control sequence is visible without infrastructure noise. Each one answers the same seven questions in a different domain.

| Implementation | What It Governs | Start Here |
|---|---|---|
| **AI Gateway** | Model access, policy, routing, budget, cache, audit | `examples/ai-gateway/app/service.py` |
| **Enterprise RAG** | Evidence permissions, freshness, citations, conflict detection | `examples/enterprise-rag/app/service.py` |
| **Agent Workflow** | Planning, tool authorization, checkpoints, review gates | `examples/agent-workflow/app/service.py` |
| **Evaluation Harness** | Golden cases, deterministic checks, release gates | `examples/evaluation-harness/app/service.py` |
| **Governance Pipeline** | Classifier signals, policy actions, review, appeals, audit | `examples/governance-moderation/app/service.py` |

Blueprint-specific runnable labs live under the example that owns the pattern. For example, latency-quality routing for `BP-16` lives under `examples/ai-gateway/labs/`. Before adding a new folder, check `docs/blueprint-implementation-matrix.md`. The default rule: add a lab under an existing example unless the work introduces a genuinely new implementation family.

---

## Blueprint Catalog

The repository tracks 37 blueprint topics across two series:

- **15 application blueprints** — customer-facing AI system architectures (`T07a`)
- **22 platform and operations blueprints** — infrastructure, scale, and governance (`T07b`)

Navigation:

- [Project Map](docs/project-map.md)
- [Blueprint Implementation Matrix](docs/blueprint-implementation-matrix.md)
- [Blueprint Index](docs/blueprints/README.md)
- [Learning Path](docs/learning-path.md)
- [Core Architecture Patterns](docs/architecture-patterns.md)

---

## Recommended Reading Order

The material builds in layers. Each part adds a control point that the previous part depends on.

1. **Part I — Foundations**: The production AI request lifecycle and why the gateway must exist before the third application ships
2. **Part II — RAG and Knowledge Systems**: Retrieval as an evidence control plane, not a prompt enhancement
3. **Part III — Agentic Systems**: Bounded autonomy, tool contracts, multi-agent coordination
4. **Part IV — Platform Operations**: Routing, caching, fallback, regional availability under load
5. **Part V — Governance and Regulated AI**: Auditability, fairness monitoring, review discipline, continuous assurance
6. **Part VI — Reference Implementations**: Code-reading guides for all five implementations

See [Learning Path](docs/learning-path.md) for the detailed sequence with per-chapter pointers to blueprints, patterns, and labs.

---

## Local HTML Reading

To generate browser-readable copies next to every Markdown file:

```bash
python3 tools/generate_reading_html.py
```

Examples: `README.md` → `README.html`, `docs/learning-path.md` → `docs/learning-path.html`. Generated reading files are excluded from Git. Diagram viewer HTML and selected demo HTML pages are explicitly allowed by `.gitignore` when they are part of the repository.

For labs with architecture diagrams, validate the diagram viewer requirement (About tab, logical, physical, runtime, and code-calling views):

```bash
python3 tools/check_diagram_packages.py
```

---

## Production AI Readiness Check

Use this as a design review for any AI system:

```text
+------------------------------------------------------------+
| PRODUCTION AI READINESS CHECK                              |
|                                                            |
| Boundary:    Is caller, tenant, app, and task normalized   |
|              before any policy, model, or tool runs?       |
|                                                            |
| Policy:      Does deterministic code decide what is        |
|              allowed, or does the model decide?            |
|                                                            |
| Context:     Is every source authorized, fresh, and        |
|              traceable before it reaches generation?       |
|                                                            |
| Execution:   Are models and tools called through typed     |
|              contracts with idempotency and failure modes? |
|                                                            |
| Validation:  Can invalid or unsafe output stop the         |
|              workflow before it reaches the caller?        |
|                                                            |
| Terminal:    Are failures typed, stable, and replay-safe   |
|              for every path, including review and deny?    |
|                                                            |
| Audit:       Can we reconstruct this decision six months   |
|              later without reading application logs?       |
|                                                            |
| Evaluation:  Can we prove behavior before and after any    |
|              model, prompt, index, or policy change?       |
+------------------------------------------------------------+
```

If any answer is no, the missing piece is not documentation. It is architecture.

---

## License

This repository uses a dual-license model:

- Documentation, diagrams, learning materials, and book content: [CC BY 4.0](LICENSE.md)
- Code samples, scripts, tests, and software examples: [Apache-2.0](LICENSE.md)
