# Examples

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

The examples should demonstrate reusable production AI architecture patterns. They are intentionally broader than individual blueprint demos.

Use [Project Map](../docs/project-map.md) and [Blueprint Implementation Matrix](../docs/blueprint-implementation-matrix.md) before adding new runnable code.

## Reference Examples

| Example | Status | Purpose |
| --- | --- | --- |
| [AI Gateway](ai-gateway/) | MVP | Model routing, budgets, caching, rate limits, audit, fallback |
| [Enterprise RAG](enterprise-rag/) | MVP | Ingestion, retrieval, citations, metadata permissions |
| [Agent Workflow](agent-workflow/) | MVP | Planning, tools, checkpoints, human review |
| [Evaluation Harness](evaluation-harness/) | MVP | Golden sets, regression gates, quality checks |
| [Governance Moderation](governance-moderation/) | MVP | Policy checks, escalation, safety audit |

Each example includes an `IMPLEMENTATION_GUIDE.md` companion for implementation-level reading, with a code navigation path, sequence-step mapping, scenario walkthroughs, and learning exercises.

## Organization Rules

The default structure is:

```text
examples/<broad-example>/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
  tests/
  web/                 optional
  labs/                optional blueprint-specific runnable labs
```

Use the five broad examples for reusable architecture families. Add a blueprint-specific lab under the owning example when the blueprint needs concrete runnable code.

Do not add a sixth top-level example unless the new work introduces a genuinely different implementation family that cannot be taught through AI Gateway, Enterprise RAG, Agent Workflow, Evaluation Harness, or Governance Moderation.

## Blueprint Labs

Blueprint-specific runnable labs live inside the broad example that owns the architecture pattern.

| Blueprint | Lab | Parent Example |
| --- | --- | --- |
| `7.1` AI coding agent | [AI Coding Agent](agent-workflow/labs/07-01-ai-coding-agent/) | [Agent Workflow](agent-workflow/) |
| `7.2` Customer support chatbot | [Customer Support Chatbot](agent-workflow/labs/07-02-customer-support-chatbot/) | [Agent Workflow](agent-workflow/) |
| `7.16` Latency vs quality | [Latency Quality Router](ai-gateway/labs/07-16-latency-quality-router/) | [AI Gateway](ai-gateway/) |

## Implementation Standard

Each example should be:

- runnable locally
- small enough to read in one sitting
- instrumented with logs/traces/metrics where practical
- covered by tests or smoke checks
- connected back to the blueprints it supports

## Run All Example Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/ai-gateway/tests
python3 -m unittest discover -s examples/ai-gateway/labs/07-16-latency-quality-router/tests
python3 -m unittest discover -s examples/agent-workflow/tests
python3 -m unittest discover -s examples/agent-workflow/labs/07-01-ai-coding-agent/tests
python3 -m unittest discover -s examples/agent-workflow/labs/07-02-customer-support-chatbot/tests
python3 -m unittest discover -s examples/enterprise-rag/tests
python3 -m unittest discover -s examples/evaluation-harness/tests
python3 -m unittest discover -s examples/governance-moderation/tests
```
