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

Recommended runnable companion: [AI Gateway](../examples/ai-gateway/) and the [7.16 Latency Quality Router lab](../examples/ai-gateway/labs/07-16-latency-quality-router/).

- `7.16` Latency vs quality trade-offs
- `7.17` Caching strategies for LLM applications
- `7.18` Rate limiting and cost management
- `7.19` Failover and fallback strategies
- `7.20` High availability and fault tolerance
- `7.21` Graceful degradation when the model is unavailable
- `7.24` AI gateway/proxy for organization-wide LLM access
- `7.26` Capacity planning
- `7.22` Multi-region deployment

## Phase 2: RAG and Knowledge Systems

Study retrieval, citations, conflict handling, document processing, and permission boundaries.

Recommended runnable companion: [Enterprise RAG](../examples/enterprise-rag/).

- `7.3` Enterprise document Q&A
- `7.25` RAG with conflicting information across sources
- `7.7` Multi-modal search
- `7.11` Unstructured document extraction
- `7.14` Legal document review
- `7.31` Financial document processing
- `7.23` E-commerce AI search

## Phase 3: Agentic Systems

Study planning, tools, memory, multi-tenancy, and bounded autonomy.

Recommended runnable companion: [Agent Workflow](../examples/agent-workflow/).

Start the implementation sequence with the [7.1 AI Coding Agent lab](../examples/agent-workflow/labs/07-01-ai-coding-agent/), then continue to the [7.2 Customer Support Chatbot lab](../examples/agent-workflow/labs/07-02-customer-support-chatbot/).

- `7.2` Customer support chatbot
- `7.8` Email assistant
- `7.15` Conversational AI with memory
- `7.1` AI coding agent
- `7.27` Multi-tenant custom chatbot platform
- `7.34` AI voice assistant
- `7.35` Multi-agent workflow system

## Phase 4: Real-Time and Event-Driven AI

Study low-latency streams, prioritization, alerts, recommendations, transcription, and live moderation.

Recommended runnable companions: [AI Gateway](../examples/ai-gateway/) for low-latency platform controls, [Agent Workflow](../examples/agent-workflow/) for action workflows, and [Governance Moderation](../examples/governance-moderation/) for live safety review.

- `7.6` Real-time recommendation system
- `7.28` Meeting summarizer at scale
- `7.29` Priority notification system
- `7.30` Cloud infrastructure anomaly detection
- `7.36` Real-time transcription
- `7.37` Live streaming content moderation

## Phase 5: Governance-Heavy AI

Study systems where auditability, fairness, compliance, and human review dominate the design.

Recommended runnable companions: [Governance Moderation](../examples/governance-moderation/) and [Evaluation Harness](../examples/evaluation-harness/).

- `7.5` Content moderation
- `7.9` Medical diagnosis assistant
- `7.10` LLM-powered fraud detection
- `7.14` Legal document review
- `7.31` Financial document processing
- `7.32` Dynamic pricing engine
- `7.33` Resume screening at 100K applications per week
