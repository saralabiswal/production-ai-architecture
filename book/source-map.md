# Book Source Map

This file maps each book chapter to its source material in the repository.

The book is the narrative teaching path. The source of truth for every architecture decision, control point, and failure mode is the repository — not the chapter that describes it. If a chapter and a blueprint disagree, update the blueprint first.

Source material lives in:

- `docs/blueprints/` — one standalone architecture document per blueprint
- `docs/patterns/` — reusable patterns that appear across multiple blueprints
- `docs/diagrams/` — diagram packages for examples and labs
- `examples/` — five production-shaped reference implementations
- `examples/*/labs/` — blueprint-specific runnable code under each reference example

## How To Read This Map

The book has 25 chapters. They do not map one-to-one to the 37 blueprints. One chapter typically draws from several blueprints to teach a single architectural idea.

```text
Book chapter
  -> teaches one production AI architecture concept
  -> uses several blueprints as case studies
  -> points to one or more runnable labs for code reading
  -> references one or more of the five examples as implementation anchors
```

When drafting a chapter, read the blueprints listed here before writing any prose. The chapter should synthesize what the blueprints teach — not invent new architecture decisions or contradict existing ones.

## Reference Example IDs

| ID | Reference Example | Path | Role in the Book |
| --- | --- | --- | --- |
| `REF-01` | AI Gateway | `examples/ai-gateway/` | Shared model access, routing, policy enforcement, cache, fallback, cost controls, and platform-level telemetry |
| `REF-02` | Enterprise RAG | `examples/enterprise-rag/` | Retrieval with source permissions, citations, freshness enforcement, document ingestion, and evidence handling |
| `REF-03` | Agent Workflow | `examples/agent-workflow/` | Planning, tool contracts, checkpointing, conversational memory, action workflows, and multi-agent coordination |
| `REF-04` | Evaluation Harness | `examples/evaluation-harness/` | Golden sets, regression gates, model judges, calibration, and continuous quality monitoring |
| `REF-05` | Governance Moderation | `examples/governance-moderation/` | Safety policy enforcement, regulated AI workflows, human review queues, escalation paths, and audit |

## Pattern IDs

| ID | Pattern | Path |
| --- | --- | --- |
| `PAT-01` | AI Gateway | `docs/patterns/ai-gateway.md` |
| `PAT-02` | RAG Systems | `docs/patterns/rag-systems.md` |
| `PAT-03` | Agent Orchestration | `docs/patterns/agent-orchestration.md` |
| `PAT-04` | Cost and Latency | `docs/patterns/cost-and-latency.md` |
| `PAT-05` | Governance and Human Review | `docs/patterns/governance-and-human-review.md` |
| `PAT-06` | Evaluation | `docs/patterns/evaluation.md` |
| `PAT-07` | Observability | `docs/patterns/observability.md` |
| `PAT-08` | Multi-Tenancy | `docs/patterns/multi-tenancy.md` |

## Part I: Foundations

The first four chapters establish the mental model the rest of the book depends on. Every production AI system runs through the same five control stages. Part I names them, shows why they must stay deterministic, and separates the three platform boundaries every organization eventually builds: the gateway, the tool executor, and the policy engine.

| Chapter | Reader Promise | Primary Blueprints | Reference Examples | Labs and Code Reading |
| --- | --- | --- | --- | --- |
| `CH-01` AI Systems Are Distributed Systems | Show why a model call is not a system, name the five control stages every production AI deployment requires, and make the case for building the gateway before the third application is written. | `7.24` AI gateway, `7.3` Enterprise document Q&A, `7.35` Multi-agent workflow, `7.37` Live streaming moderation | `REF-01`, `REF-02`, `REF-03`, `REF-05` | Start with `GatewayService.handle()` in `examples/ai-gateway/app/service.py`. Compare with `EnterpriseDocumentQaService.answer()` and `MultiAgentWorkflowService.run()` to see the same control sequence across three different system families. |
| `CH-02` The Core Production AI Architecture Pattern | Build the reusable mental model: request boundary, policy, context assembly, model or tool execution, output validation, audit, and evaluation. Show how all five reference implementations share this shape. | `7.24`, `7.16`, `7.18`, `7.3`, `7.5`, `7.35` | All five reference examples | Use the five top-level `service.py` files as the chapter's implementation map. |
| `CH-03` Deterministic Controls Around Probabilistic Models | Show precisely why policy, schema validation, routing decisions, budget enforcement, and audit must stay deterministic even when model output is not. | `7.16`, `7.18`, `7.21`, `7.5`, `7.10`, `7.33` | `REF-01`, `REF-04`, `REF-05` | `07-16-latency-quality-router`, `07-18-rate-limiting-cost-management`, `07-05-ai-content-moderation`, `07-10-llm-fraud-detection` |
| `CH-04` Model Gateways, Tool Executors, and Policy Engines | Distinguish the three major production boundaries — model access, tool side effects, and policy decisions — and explain what goes wrong when the same service tries to own all three. | `7.24`, `7.1`, `7.2`, `7.4`, `7.34`, `7.35` | `REF-01`, `REF-03`, `REF-05` | `examples/ai-gateway/`, `07-01-ai-coding-agent`, `07-02-customer-support-chatbot`, `07-34-voice-assistant` |

## Part II: RAG and Knowledge Systems

| Chapter | Reader Promise | Primary Blueprints | Reference Examples | Labs and Code Reading |
| --- | --- | --- | --- | --- |
| `CH-05` Enterprise Document Q&A | Design a production RAG system with idempotency, source permissions, citation policy, answer validation, and a complete audit trail. | `7.3` Enterprise document Q&A | `REF-02` | `examples/enterprise-rag/`, `07-03-enterprise-document-qa` |
| `CH-06` Retrieval with Permissions, Freshness, and Citations | Add ACL enforcement, source freshness checking, citation resolution, and evidence filtering to a retrieval system that must serve multiple tenants with different access rights. | `7.3`, `7.14` Legal document review, `7.31` Financial document processing | `REF-02`, `REF-05` | `07-03-enterprise-document-qa`, `07-14-legal-document-review`, `07-31-financial-document-processing` |
| `CH-07` Multi-Modal Search | Extend retrieval to images, audio, and structured data. Explain ranking normalization across modality types and how to present mixed evidence without misleading the model. | `7.7` Multi-modal search, `7.23` E-commerce AI search | `REF-02` | `07-07-multimodal-search`, `07-23-ecommerce-ai-search` |
| `CH-08` Conflicting Sources and Evidence Ranking | Design a system that detects when sources disagree, ranks evidence by recency and authority, escalates unresolvable conflicts, and knows when not to answer. | `7.25` Conflicting-source RAG, `7.23`, `7.14` | `REF-02`, `REF-05` | `07-25-conflicting-source-rag`, `07-23-ecommerce-ai-search`, `07-14-legal-document-review` |

## Part III: Agentic Systems

| Chapter | Reader Promise | Primary Blueprints | Reference Examples | Labs and Code Reading |
| --- | --- | --- | --- | --- |
| `CH-09` Bounded Autonomy | Show how to let an agent plan multi-step work without giving it ownership of policy decisions, tool authorization, or final authority over consequential actions. | `7.1` AI coding agent, `7.2` Customer support chatbot, `7.12` Personalized learning assistant | `REF-03`, `REF-05` | `07-01-ai-coding-agent`, `07-02-customer-support-chatbot`, `07-12-personalized-learning-assistant` |
| `CH-10` Tool Use, Checkpoints, and Human Review | Design safe tool execution with typed contracts, idempotent retries, state checkpointing, review queue routing, and audit that captures every tool invocation and its outcome. | `7.2`, `7.8` Email assistant, `7.15` Conversational memory, `7.29` Priority notification system, `7.34` Voice assistant | `REF-03`, `REF-05` | `07-02-customer-support-chatbot`, `07-08-email-assistant`, `07-15-conversational-ai-memory`, `07-29-priority-notification-system`, `07-34-voice-assistant` |
| `CH-11` Coding Agents and Code Migration | Teach repository-scoped authorization, patch planning with rollback, code review integration, test validation gates, and how to recover when a code-changing agent produces output that fails tests. | `7.1`, `7.4` Code generation and review, `7.13` Automated code migration | `REF-03`, `REF-04` | `07-01-ai-coding-agent`, `07-04-code-generation-review`, `07-13-automated-code-migration` |
| `CH-12` Multi-Agent Workflow Systems | Explain when multiple agents reduce complexity and when they add coordination risk. Show how a coordinator maintains policy, detects conflicts across agent outputs, and routes disagreements to human review. | `7.35` Multi-agent workflow system, `7.27` Multi-tenant chatbot platform, `7.30` Cloud anomaly detection | `REF-03`, `REF-01`, `REF-04` | `07-35-multi-agent-workflow-system`, `07-27-multi-tenant-chatbot-platform`, `07-30-cloud-anomaly-detection` |

## Part IV: Platform Operations

| Chapter | Reader Promise | Primary Blueprints | Reference Examples | Labs and Code Reading |
| --- | --- | --- | --- | --- |
| `CH-13` Latency, Quality, and Cost | Show how to make latency, quality, and cost explicit routing tradeoffs — not emergent consequences — by building routing logic that knows what each model tier costs and what it delivers. | `7.16` Latency vs quality, `7.18` Rate limiting and cost, `7.26` Capacity planning, `7.6` Real-time recommendation | `REF-01`, `REF-04` | `07-16-latency-quality-router`, `07-18-rate-limiting-cost-management`, `07-26-ai-capacity-planning`, `07-06-real-time-recommendation` |
| `CH-14` Caching and Capacity Planning | Design semantic response caching, tenant-safe cache key construction, quota planning, and demand forecasting. Explain where caching is unsafe and what it costs to get it wrong. | `7.17` LLM caching strategies, `7.26`, `7.18`, `7.23` | `REF-01`, `REF-02` | `07-17-llm-caching-strategies`, `07-26-ai-capacity-planning`, `07-18-rate-limiting-cost-management` |
| `CH-15` Failover, Fallback, and Graceful Degradation | Teach degraded behavior as a designed product state — a response the system returns intentionally when a provider is unavailable — not an unhandled error condition. | `7.19` Failover and fallback, `7.21` Graceful degradation, `7.20` High availability | `REF-01`, `REF-04` | `07-19-failover-fallback`, `07-21-graceful-degradation`, `07-20-high-availability-fault-tolerance` |
| `CH-16` High Availability and Multi-Region AI | Design provider health monitoring, region routing, data residency enforcement, replication strategy, and incident recovery for AI systems that cannot afford a single-region failure. | `7.20`, `7.22` Multi-region AI deployment, `7.24`, `7.30` | `REF-01`, `REF-03` | `07-20-high-availability-fault-tolerance`, `07-22-multi-region-ai-deployment`, `07-30-cloud-anomaly-detection` |

## Part V: Governance and Regulated AI

| Chapter | Reader Promise | Primary Blueprints | Reference Examples | Labs and Code Reading |
| --- | --- | --- | --- | --- |
| `CH-17` Content Moderation | Build moderation as a policy enforcement system — classifier signal, action ladder, reputation history, review queue, idempotent enforcement, and audit — not a single model call that returns a score. | `7.5` AI content moderation, `7.37` Live streaming moderation | `REF-05`, `REF-04` | `07-05-ai-content-moderation`, `07-37-live-streaming-content-moderation` |
| `CH-18` Medical, Legal, Financial, and Hiring Systems | Design AI systems where the model is an evidence supplier and a human or deterministic rule makes the final decision. Show what changes architecturally when that boundary is a regulatory requirement, not a design preference. | `7.9` Medical diagnosis assistant, `7.10` Fraud detection, `7.14` Legal document review, `7.31` Financial document processing, `7.33` Resume screening | `REF-05`, `REF-02`, `REF-04` | `07-09-medical-diagnosis-assistant`, `07-10-llm-fraud-detection`, `07-14-legal-document-review`, `07-31-financial-document-processing`, `07-33-resume-screening` |
| `CH-19` Auditability, Fairness, and Review | Design the review queue, reason code schema, audit evidence structure, fairness monitoring, and appeal path that regulated AI systems require to operate under external scrutiny. | `7.32` Dynamic pricing, `7.33`, `7.5`, `7.9`, `7.37` | `REF-05`, `REF-04` | `07-32-dynamic-pricing-engine`, `07-33-resume-screening`, `07-05-ai-content-moderation`, `07-37-live-streaming-content-moderation` |
| `CH-20` Evaluation and Continuous Assurance | Build regression testing, golden scenario sets, model judge calibration, and continuous quality monitoring as a platform capability — not a pre-release checklist. | Cross-cutting; use `7.3`, `7.5`, `7.10`, `7.24`, `7.35` as examples | `REF-04`, plus all other reference examples | `examples/evaluation-harness/`, plus tests from selected labs |

## Part VI: Reference Implementations

The final five chapters are reading guides for the reference implementations. Each chapter explains what the code is doing, why each control point exists, and what would break if it were removed.

| Chapter | Reader Promise | Primary Blueprints | Reference Example | Labs and Code Reading |
| --- | --- | --- | --- | --- |
| `CH-21` AI Gateway | Walk through the full AI Gateway reference implementation — every platform control, every adapter, every lab — as a complete production-grade model access platform. | `7.24`, `7.16`, `7.17`, `7.18`, `7.19`, `7.20`, `7.21`, `7.22`, `7.26`, `7.36` | `REF-01` | `examples/ai-gateway/` and all `examples/ai-gateway/labs/*` |
| `CH-22` Enterprise RAG | Walk through retrieval, chunking, permission enforcement, generation, citation resolution, document extraction, and search across the full Enterprise RAG implementation. | `7.3`, `7.7`, `7.11`, `7.14`, `7.23`, `7.25`, `7.28`, `7.31` | `REF-02` | `examples/enterprise-rag/` and all `examples/enterprise-rag/labs/*` |
| `CH-23` Agent Workflow | Walk through planning, tool contracts, checkpointing, conversational memory, action workflows, and multi-agent coordination across the full Agent Workflow implementation. | `7.1`, `7.2`, `7.4`, `7.8`, `7.12`, `7.13`, `7.15`, `7.27`, `7.29`, `7.30`, `7.34`, `7.35` | `REF-03` | `examples/agent-workflow/` and all `examples/agent-workflow/labs/*` |
| `CH-24` Evaluation Harness | Walk through the evaluation harness as the quality-control backbone for the entire book — golden sets, regression gates, judges, and calibration across every system family. | Cross-cutting; supports all 37 blueprints | `REF-04` | `examples/evaluation-harness/`, lab tests, and selected golden-scenario examples |
| `CH-25` Governance Pipeline | Walk through safety policy enforcement, regulated workflow design, human review queues, escalation, audit, and fairness monitoring across the full Governance Moderation implementation. | `7.5`, `7.9`, `7.10`, `7.32`, `7.33`, `7.37` | `REF-05` | `examples/governance-moderation/` and all `examples/governance-moderation/labs/*` |

## Coverage Check

All 37 source blueprints are accounted for in this chapter map.

| Source Range | Covered In |
| --- | --- |
| `7.1` – `7.4` | Part III, Part VI |
| `7.5`, `7.9`, `7.10`, `7.32`, `7.33`, `7.37` | Part V, Part VI |
| `7.3`, `7.7`, `7.11`, `7.14`, `7.23`, `7.25`, `7.28`, `7.31` | Part II, Part VI |
| `7.6`, `7.16` – `7.22`, `7.24`, `7.26`, `7.36` | Part IV, Part VI |
| `7.8`, `7.12`, `7.13`, `7.15`, `7.27`, `7.29`, `7.30`, `7.34`, `7.35` | Part III, Part VI |

## Writing Rule

When drafting any chapter, work in this order:

1. Read every blueprint listed for that chapter in this map.
2. Read the listed pattern files.
3. Run or inspect the listed labs.
4. Write the chapter using simple teaching diagrams. Keep the production-detail diagrams in the repo diagram packages.
5. Link the Reference Code section to primary code paths. Point to this map for the full index.
6. Do not duplicate implementation detail that already lives in a blueprint or lab. Synthesize and teach. Do not fork.
