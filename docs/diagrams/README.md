# Architecture Diagrams

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This directory contains docs-first architecture diagrams for the blueprint library.

The preferred format is Mermaid inside Markdown because it renders in GitHub, stays reviewable in pull requests, and does not require a frontend build pipeline.

Each architecture scenario should include both Markdown diagrams and a standalone HTML verifier for browser review.

For labs, this is a mandatory completion requirement. The `diagrams.html` verifier must include the `About` tab in addition to logical, physical, runtime, and code-calling views. Run `python3 tools/check_diagram_packages.py` after adding or changing a diagram package.

## Diagram Types

- Logical view: responsibilities and control flow
- Physical view: deployable services, stores, providers, and operations
- Runtime sequence: one request moving through the system
- Code calling sequence: actual implementation call path with numbered methods
- About tab: story-driven technical explanation of the architecture's purpose
- HTML verifier: tabbed, browser-readable rendering of the standard diagram views

## Required Package Structure

```text
docs/diagrams/<scenario-slug>/
  README.md
  logical.md
  physical.md
  runtime-sequence.md
  code-calling-sequence.md
  diagrams.html
```

Use the reusable package template in:

[docs/templates/diagram-package](../templates/diagram-package/)

## Current Diagram Packages

- [AI Coding Agent](ai-coding-agent/)
- [AI Content Moderation](ai-content-moderation/)
- [AI Capacity Planning](ai-capacity-planning/)
- [Automated Code Migration](automated-code-migration/)
- [AI Gateway](ai-gateway/)
- [Code Generation and Review](code-generation-review/)
- [Cloud Anomaly Detection](cloud-anomaly-detection/)
- [Conflicting-source RAG](conflicting-source-rag/)
- [Conversational AI Memory](conversational-ai-memory/)
- [Customer Support Chatbot](customer-support-chatbot/)
- [Dynamic Pricing Engine](dynamic-pricing-engine/)
- [E-commerce AI Search](ecommerce-ai-search/)
- [Email Assistant](email-assistant/)
- [Enterprise Document Q&A](enterprise-document-qa/)
- [Failover and Fallback](failover-fallback/)
- [Financial Document Processing](financial-document-processing/)
- [Latency Quality Router](latency-quality-router/)
- [LLM Caching Strategies](llm-caching-strategies/)
- [Legal Document Review](legal-document-review/)
- [Live Streaming Content Moderation](live-streaming-content-moderation/)
- [Meeting Summarizer](meeting-summarizer/)
- [Multi-modal Search](multimodal-search/)
- [Multi-region AI Deployment](multi-region-ai-deployment/)
- [Multi-agent Workflow System](multi-agent-workflow-system/)
- [Multi-tenant Chatbot Platform](multi-tenant-chatbot-platform/)
- [Personalized Learning Assistant](personalized-learning-assistant/)
- [Priority Notification System](priority-notification-system/)
- [Real-time AI Recommendation](real-time-recommendation/)
- [Real-time Transcription](real-time-transcription/)
- [Rate Limiting and Cost Management](rate-limiting-cost-management/)
- [Unstructured Document Extraction](unstructured-document-extraction/)
- [Resume Screening](resume-screening/)
- [Voice Assistant](voice-assistant/)
- [Agent Workflow](agent-workflow/)
- [Enterprise RAG](enterprise-rag/)
- [Evaluation Harness](evaluation-harness/)
- [Governance Moderation](governance-moderation/)
- [Graceful Degradation](graceful-degradation/)
- [High Availability and Fault Tolerance](high-availability-fault-tolerance/)
- [LLM-powered Fraud Detection](llm-fraud-detection/)
- [Medical Diagnosis Assistant](medical-diagnosis-assistant/)
