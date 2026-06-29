# Blueprint Index

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This catalog tracks all 37 architecture blueprints from the imported source material.

For implementation ownership, runnable examples, labs, and book mapping, use the [Blueprint Implementation Matrix](../blueprint-implementation-matrix.md). For the overall repository organization, use the [Project Map](../project-map.md).

Blueprints use the `BP-xx` ID convention. Use uppercase IDs in prose and tables
(`BP-01`) and lowercase IDs in file paths (`bp-01-ai-coding-agent.md`). See
[ID Conventions](../id-conventions.md) for the full repository scheme.

Status values:

- `Source imported`: available in the HTML source artifact
- `Markdown pending`: needs conversion into a standalone blueprint note
- `Example planned`: should eventually connect to runnable code

| ID | Blueprint | Area | Difficulty | Markdown |
| --- | --- | --- | --- | --- |
| BP-01 | Design an AI Coding Agent | Agentic AI | Hard | [Draft](bp-01-ai-coding-agent.md) |
| BP-02 | Design an AI-powered customer support chatbot | Agentic AI | Medium | [Draft](bp-02-customer-support-chatbot.md) |
| BP-03 | Design a document Q&A system for enterprise use | RAG | Medium | [Draft](bp-03-enterprise-document-qa.md) |
| BP-04 | Design a code generation and review system | AI System Design | Medium | [Draft](bp-04-code-generation-and-review.md) |
| BP-05 | Design a content moderation system using AI | Governance | Medium | [Draft](bp-05-content-moderation.md) |
| BP-06 | Design a real-time AI recommendation system | AI System Design | Medium | [Draft](bp-06-real-time-recommendation.md) |
| BP-07 | Design a multi-modal search system | RAG | Hard | [Draft](bp-07-multimodal-search.md) |
| BP-08 | Design an AI-powered email assistant | Agentic AI | Medium | [Draft](bp-08-email-assistant.md) |
| BP-09 | Design a medical diagnosis assistant using AI | Agentic AI, Governance | Hard | [Draft](bp-09-medical-diagnosis-assistant.md) |
| BP-10 | Design a fraud detection system powered by LLMs | Governance | Medium | [Draft](bp-10-llm-fraud-detection.md) |
| BP-11 | Design an AI-powered data extraction pipeline from unstructured documents | RAG | Medium | [Draft](bp-11-unstructured-document-extraction.md) |
| BP-12 | Design a personalized learning assistant | Agentic AI | Medium | [Draft](bp-12-personalized-learning-assistant.md) |
| BP-13 | Design an AI system for automated code migration | AI System Design | Hard | [Draft](bp-13-automated-code-migration.md) |
| BP-14 | Design an AI-powered legal document review system | RAG, Governance | Hard | [Draft](bp-14-legal-document-review.md) |
| BP-15 | Design a conversational AI system with memory across sessions | Agentic AI | Hard | [Draft](bp-15-conversational-ai-memory.md) |
| BP-16 | Design for latency vs quality trade-offs in AI systems | Platform Ops | Medium | [Draft](bp-16-latency-vs-quality.md) |
| BP-17 | Implement caching strategies for LLM applications | Platform Ops | Medium | [Draft](bp-17-llm-caching-strategies.md) |
| BP-18 | Design rate limiting and cost management for AI APIs | Platform Ops | Medium | [Draft](bp-18-rate-limiting-cost-management.md) |
| BP-19 | Handle failover and fallback strategies for AI systems | Platform Ops | Medium | [Draft](bp-19-failover-fallback.md) |
| BP-20 | Design high availability and fault tolerance for AI systems | Platform Ops | Hard | [Draft](bp-20-high-availability-fault-tolerance.md) |
| BP-21 | Design graceful degradation when the model is unavailable | Platform Ops | Medium | [Draft](bp-21-graceful-degradation.md) |
| BP-22 | Multi-region deployment of AI systems | Platform Ops | Hard | [Draft](bp-22-multi-region-ai-deployment.md) |
| BP-23 | Design an AI-powered search engine for e-commerce | RAG | Medium | [Draft](bp-23-ecommerce-ai-search.md) |
| BP-24 | Design an AI gateway/proxy for managing LLM access | AI System Design | Hard | [Draft](bp-24-ai-gateway-proxy.md) |
| BP-25 | Design a RAG system that handles conflicting information | RAG | Hard | [Draft](bp-25-conflicting-source-rag.md) |
| BP-26 | Capacity planning for an AI system | Platform Ops | Medium | [Draft](bp-26-ai-capacity-planning.md) |
| BP-27 | Multi-tenant AI chatbot platform | Agentic AI | Hard | [Draft](bp-27-multi-tenant-chatbot-platform.md) |
| BP-28 | AI meeting summarizer for thousands of meetings daily | AI System Design | Medium | [Draft](bp-28-meeting-summarizer.md) |
| BP-29 | AI notification system that prioritizes instead of broadcasting | AI System Design | Medium | [Draft](bp-29-priority-notification-system.md) |
| BP-30 | AI-powered anomaly detection for cloud infrastructure | AI System Design | Medium | [Draft](bp-30-cloud-anomaly-detection.md) |
| BP-31 | AI-powered document processing for financial institutions | RAG, Governance | Hard | [Draft](bp-31-financial-document-processing.md) |
| BP-32 | AI dynamic pricing engine | Governance | Hard | [Draft](bp-32-dynamic-pricing-engine.md) |
| BP-33 | AI resume screening for 100K applications per week | Governance | Hard | [Draft](bp-33-resume-screening.md) |
| BP-34 | AI voice assistant architecture | Agentic AI | Medium | [Draft](bp-34-voice-assistant.md) |
| BP-35 | Multi-agent workflow system | Agentic AI, Platform Ops | Hard | [Draft](bp-35-multi-agent-workflow-system.md) |
| BP-36 | Real-time AI transcription for concurrent audio streams | AI System Design | Hard | [Draft](bp-36-real-time-transcription.md) |
| BP-37 | AI-powered live streaming content moderation | Governance | Hard | [Draft](bp-37-live-streaming-content-moderation.md) |

## Conversion Plan

Each source blueprint should become one Markdown file using:

[Blueprint Template](../templates/blueprint-template.md)

Recommended filename format:

```text
bp-01-ai-coding-agent.md
bp-02-customer-support-chatbot.md
...
bp-37-live-streaming-content-moderation.md
```
