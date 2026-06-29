# Learning Path

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This repo contains 37 production-style AI architecture blueprints. The best learning sequence is by architectural dependency, not numeric order.

Use this page for reading order. Use [Project Map](project-map.md) for repository structure and [Blueprint Implementation Matrix](blueprint-implementation-matrix.md) to see which pattern, example, and lab owns each blueprint.

## Phase 1: Core Production AI Platform

Learn the platform mechanics that every serious AI system needs.

Recommended runnable companion: [AI Gateway](../examples/ai-gateway/) and the [BP-16 Latency Quality Router lab](../examples/ai-gateway/labs/bp-16-latency-vs-quality/).

- `BP-16` Latency vs quality trade-offs
- `BP-17` Caching strategies for LLM applications
- `BP-18` Rate limiting and cost management
- `BP-19` Failover and fallback strategies
- `BP-20` High availability and fault tolerance
- `BP-21` Graceful degradation when the model is unavailable
- `BP-24` AI gateway/proxy for organization-wide LLM access
- `BP-26` Capacity planning
- `BP-22` Multi-region deployment

## Phase 2: RAG and Knowledge Systems

Study retrieval, citations, conflict handling, document processing, and permission boundaries.

Recommended runnable companion: [Enterprise RAG](../examples/enterprise-rag/).

- `BP-03` Enterprise document Q&A
- `BP-25` RAG with conflicting information across sources
- `BP-07` Multi-modal search
- `BP-11` Unstructured document extraction
- `BP-14` Legal document review
- `BP-31` Financial document processing
- `BP-23` E-commerce AI search

## Phase 3: Agentic Systems

Study planning, tools, memory, multi-tenancy, and bounded autonomy.

Recommended runnable companion: [Agent Workflow](../examples/agent-workflow/).

Start the implementation sequence with the [BP-01 AI Coding Agent lab](../examples/agent-workflow/labs/bp-01-ai-coding-agent/), then continue to the [BP-02 Customer Support Chatbot lab](../examples/agent-workflow/labs/bp-02-customer-support-chatbot/).

- `BP-02` Customer support chatbot
- `BP-08` Email assistant
- `BP-15` Conversational AI with memory
- `BP-01` AI coding agent
- `BP-27` Multi-tenant custom chatbot platform
- `BP-34` AI voice assistant
- `BP-35` Multi-agent workflow system

## Phase 4: Real-Time and Event-Driven AI

Study low-latency streams, prioritization, alerts, recommendations, transcription, and live moderation.

Recommended runnable companions: [AI Gateway](../examples/ai-gateway/) for low-latency platform controls, [Agent Workflow](../examples/agent-workflow/) for action workflows, and [Governance Moderation](../examples/governance-moderation/) for live safety review.

- `BP-06` Real-time recommendation system
- `BP-28` Meeting summarizer at scale
- `BP-29` Priority notification system
- `BP-30` Cloud infrastructure anomaly detection
- `BP-36` Real-time transcription
- `BP-37` Live streaming content moderation

## Phase 5: Governance-Heavy AI

Study systems where auditability, fairness, compliance, and human review dominate the design.

Recommended runnable companions: [Governance Moderation](../examples/governance-moderation/) and [Evaluation Harness](../examples/evaluation-harness/).

- `BP-05` Content moderation
- `BP-09` Medical diagnosis assistant
- `BP-10` LLM-powered fraud detection
- `BP-14` Legal document review
- `BP-31` Financial document processing
- `BP-32` Dynamic pricing engine
- `BP-33` Resume screening at 100K applications per week
