# Book Outline

Working title:

**Production AI Architecture Blueprints**

## Positioning

A reference guide for engineers and architects building AI systems that operate in production — under real load, with real data, in organizations that have compliance obligations, cost constraints, and more than one team.

This book does not teach how to call an API. It teaches what breaks when a model call becomes a system, and what to build so it does not break again.

The intended reader is a staff or senior engineer who has already shipped something with an LLM and is now facing the harder questions: how to enforce policy, how to ground answers in evidence the user is authorized to see, how to audit every decision, and how to keep the system reliable when a provider has an incident at 2 AM.

## Relationship to the Repository

The book is the narrative teaching layer. Every design decision, control point, and failure mode described in the book has a corresponding source in the repository. The working source of truth is always the repository, never the book.

- [Architecture blueprints](../docs/blueprints/README.md) — one standalone architecture document per production AI blueprint
- [Pattern library](../docs/patterns/README.md) — reusable patterns that appear across multiple blueprints
- [Runnable examples](../examples/README.md) — five production-shaped reference implementations engineers can read and run
- [Project map](../docs/project-map.md) — how the repository layers fit together
- [Blueprint implementation matrix](../docs/blueprint-implementation-matrix.md) — status of all 37 blueprints
- [Book source map](source-map.md) — which blueprints, patterns, and labs feed each chapter

If a chapter disagrees with a blueprint, the blueprint is updated first. The book synthesizes the repository. It does not fork it.

## Draft Structure

### Part I: Foundations

The first four chapters build the mental model the rest of the book returns to. Every production AI system — RAG pipeline, coding agent, moderation workflow, regulated decision system — runs through the same five control stages: boundary, policy, context, model or tools, validation and audit. Part I names those stages, explains why they must be deterministic even when the model is not, and separates the three major production boundaries that every organization eventually needs: the gateway, the tool executor, and the policy engine.

1. [AI Systems Are Distributed Systems](chapters/01-ai-systems-are-distributed-systems.md)
2. [The Core Production AI Architecture Pattern](chapters/02-the-core-production-ai-architecture-pattern.md)
3. [Deterministic Controls Around Probabilistic Models](chapters/03-deterministic-controls-around-probabilistic-models.md)
4. [Model Gateways, Tool Executors, and Policy Engines](chapters/04-model-gateways-tool-executors-and-policy-engines.md)

### Part II: RAG and Knowledge Systems

Retrieval-augmented generation is not a prompt technique. It is a distributed subsystem with its own data model, permission scheme, freshness requirements, failure modes, and audit obligations. Part II builds a production RAG system from first principles, then adds the controls that enterprise deployments require: source permissions, freshness enforcement, citation policy, multi-modal evidence, and conflict resolution across sources that disagree.

5. [Enterprise Document Q&A](chapters/05-enterprise-document-qa.md)
6. [Retrieval with Permissions, Freshness, and Citations](chapters/06-retrieval-with-permissions-freshness-and-citations.md)
7. [Multi-Modal Search](chapters/07-multi-modal-search.md)
8. [Conflicting Sources and Evidence Ranking](chapters/08-conflicting-sources-and-evidence-ranking.md)

### Part III: Agentic Systems

An agent that can plan, call tools, and coordinate other agents is also an agent that can take unrecoverable actions, accumulate state inconsistencies, and make decisions the organization cannot explain. Part III teaches bounded autonomy — how to let agents do useful work while keeping policy, side effects, state, and human review under deterministic control.

9. [Bounded Autonomy](chapters/09-bounded-autonomy.md)
10. [Tool Use, Checkpoints, and Human Review](chapters/10-tool-use-checkpoints-and-human-review.md)
11. [Coding Agents and Code Migration](chapters/11-coding-agents-and-code-migration.md)
12. [Multi-Agent Workflow Systems](chapters/12-multi-agent-workflow-systems.md)

### Part IV: Platform Operations

A model call that works at ten requests per second may not work at two hundred. A provider that is reliable for one team may become a single point of failure for six. Part IV covers the platform controls that keep AI systems reliable under real load: latency and cost routing, semantic caching, capacity planning, failover, graceful degradation, and multi-region deployment with data residency constraints.

13. [Latency, Quality, and Cost](chapters/13-latency-quality-and-cost.md)
14. [Caching and Capacity Planning](chapters/14-caching-and-capacity-planning.md)
15. [Failover, Fallback, and Graceful Degradation](chapters/15-failover-fallback-and-graceful-degradation.md)
16. [High Availability and Multi-Region AI](chapters/16-high-availability-and-multi-region-ai.md)

### Part V: Governance and Regulated AI

In financial services, healthcare, legal, and hiring contexts, the model is not the decision-maker. It is an evidence supplier. The system must enforce that boundary explicitly, produce a complete audit trail, support human review and appeal, and demonstrate fairness across populations. Part V teaches how to build AI systems that meet these requirements by design, not by instrumentation added after an incident.

17. [Content Moderation](chapters/17-content-moderation.md)
18. [Medical, Legal, Financial, and Hiring Systems](chapters/18-medical-legal-financial-and-hiring-systems.md)
19. [Auditability, Fairness, and Review](chapters/19-auditability-fairness-and-review.md)
20. [Evaluation and Continuous Assurance](chapters/20-evaluation-and-continuous-assurance.md)

### Part VI: Reference Implementations

The final five chapters walk through the repository's five reference implementations in full. Each implementation is a production-shaped codebase that demonstrates how the architectural patterns from earlier chapters translate into running systems. These chapters are reading guides: they explain what the code is doing, why each control point exists, and what would break if it were removed.

21. [AI Gateway](chapters/21-ai-gateway.md)
22. [Enterprise RAG](chapters/22-enterprise-rag.md)
23. [Agent Workflow](chapters/23-agent-workflow.md)
24. [Evaluation Harness](chapters/24-evaluation-harness.md)
25. [Governance Pipeline](chapters/25-governance-pipeline.md)
