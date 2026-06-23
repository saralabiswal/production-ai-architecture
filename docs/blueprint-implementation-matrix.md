# Blueprint Implementation Matrix

This matrix is the authoritative record of the 37 production AI blueprints in this repository. It tracks what has been built, what remains in draft, and how each blueprint connects to the learning path, the pattern library, the runnable examples, and the book manuscript.

Status definitions:

- `Stub` — a placeholder document exists, but the blueprint has not been fully drafted.
- `Draft` — a standalone blueprint document exists with requirements, architecture, runtime flow, and failure analysis.
- `Reference example` — the owning example demonstrates the main architecture family for this blueprint.
- `Runnable lab` — blueprint-specific runnable code exists under the owning example's `labs/` directory.

| ID | Blueprint | Learning Phase | Primary Pattern | Owning Example | Lab or Implementation | Status |
| --- | --- | --- | --- | --- | --- | --- |
| `7.1` | AI coding agent | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/07-01-ai-coding-agent/` | Draft; runnable lab |
| `7.2` | Customer support chatbot | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/07-02-customer-support-chatbot/` | Draft; runnable lab |
| `7.3` | Enterprise document question answering | RAG and knowledge systems | RAG systems | `examples/enterprise-rag/` | `examples/enterprise-rag/labs/07-03-enterprise-document-qa/` | Draft; runnable lab |
| `7.4` | Code generation and review | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/07-04-code-generation-review/` | Draft; runnable lab |
| `7.5` | AI content moderation | Governance-heavy AI | Governance and human review | `examples/governance-moderation/` | `examples/governance-moderation/labs/07-05-ai-content-moderation/` | Draft; runnable lab |
| `7.6` | Real-time AI recommendation | Real-time and event-driven AI | Cost and latency management | `examples/ai-gateway/` | `examples/ai-gateway/labs/07-06-real-time-recommendation/` | Draft; runnable lab |
| `7.7` | Multi-modal search | RAG and knowledge systems | RAG systems | `examples/enterprise-rag/` | `examples/enterprise-rag/labs/07-07-multimodal-search/` | Draft; runnable lab |
| `7.8` | Email assistant | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/07-08-email-assistant/` | Draft; runnable lab |
| `7.9` | Medical diagnosis assistant | Governance-heavy AI | Governance and human review | `examples/governance-moderation/` | `examples/governance-moderation/labs/07-09-medical-diagnosis-assistant/` | Draft; runnable lab |
| `7.10` | LLM-powered fraud detection | Governance-heavy AI | Governance and human review | `examples/governance-moderation/` | `examples/governance-moderation/labs/07-10-llm-fraud-detection/` | Draft; runnable lab |
| `7.11` | Unstructured document extraction | RAG and knowledge systems | RAG systems | `examples/enterprise-rag/` | `examples/enterprise-rag/labs/07-11-unstructured-document-extraction/` | Draft; runnable lab |
| `7.12` | Personalized learning assistant | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/07-12-personalized-learning-assistant/` | Draft; runnable lab |
| `7.13` | Automated code migration | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/07-13-automated-code-migration/` | Draft; runnable lab |
| `7.14` | Legal document review | RAG and knowledge systems | RAG systems | `examples/enterprise-rag/` | `examples/enterprise-rag/labs/07-14-legal-document-review/` | Draft; runnable lab |
| `7.15` | Conversational AI memory | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/07-15-conversational-ai-memory/` | Draft; runnable lab |
| `7.16` | Latency vs quality trade-offs | Core production AI platform | Cost and latency management | `examples/ai-gateway/` | `examples/ai-gateway/labs/07-16-latency-quality-router/` | Draft; runnable lab |
| `7.17` | LLM caching strategies | Core production AI platform | AI gateway | `examples/ai-gateway/` | `examples/ai-gateway/labs/07-17-llm-caching-strategies/` | Draft; runnable lab |
| `7.18` | Rate limiting and cost management | Core production AI platform | Cost and latency management | `examples/ai-gateway/` | `examples/ai-gateway/labs/07-18-rate-limiting-cost-management/` | Draft; runnable lab |
| `7.19` | Failover and fallback | Core production AI platform | AI gateway | `examples/ai-gateway/` | `examples/ai-gateway/labs/07-19-failover-fallback/` | Draft; runnable lab |
| `7.20` | High availability and fault tolerance | Core production AI platform | Observability | `examples/ai-gateway/` | `examples/ai-gateway/labs/07-20-high-availability-fault-tolerance/` | Draft; runnable lab |
| `7.21` | Graceful degradation | Core production AI platform | AI gateway | `examples/ai-gateway/` | `examples/ai-gateway/labs/07-21-graceful-degradation/` | Draft; runnable lab |
| `7.22` | Multi-region AI deployment | Core production AI platform | Observability | `examples/ai-gateway/` | `examples/ai-gateway/labs/07-22-multi-region-ai-deployment/` | Draft; runnable lab |
| `7.23` | E-commerce AI search | RAG and knowledge systems | RAG systems | `examples/enterprise-rag/` | `examples/enterprise-rag/labs/07-23-ecommerce-ai-search/` | Draft; runnable lab |
| `7.24` | AI gateway and proxy | Core production AI platform | AI gateway | `examples/ai-gateway/` | Broad reference example | Draft; reference example exists |
| `7.25` | Conflicting-source RAG | RAG and knowledge systems | RAG systems | `examples/enterprise-rag/` | `examples/enterprise-rag/labs/07-25-conflicting-source-rag/` | Draft; runnable lab |
| `7.26` | AI capacity planning | Core production AI platform | Cost and latency management | `examples/ai-gateway/` | `examples/ai-gateway/labs/07-26-ai-capacity-planning/` | Draft; runnable lab |
| `7.27` | Multi-tenant chatbot platform | Agentic systems | Multi-tenancy | `examples/agent-workflow/` | `examples/agent-workflow/labs/07-27-multi-tenant-chatbot-platform/` | Draft; runnable lab |
| `7.28` | Meeting summarizer at scale | Real-time and event-driven AI | RAG systems | `examples/enterprise-rag/` | `examples/enterprise-rag/labs/07-28-meeting-summarizer/` | Draft; runnable lab |
| `7.29` | Priority notification system | Real-time and event-driven AI | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/07-29-priority-notification-system/` | Draft; runnable lab |
| `7.30` | Cloud infrastructure anomaly detection | Real-time and event-driven AI | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/07-30-cloud-anomaly-detection/` | Draft; runnable lab |
| `7.31` | Financial document processing | RAG and knowledge systems | RAG systems | `examples/enterprise-rag/` | `examples/enterprise-rag/labs/07-31-financial-document-processing/` | Draft; runnable lab |
| `7.32` | Dynamic pricing engine | Governance-heavy AI | Governance and human review | `examples/governance-moderation/` | `examples/governance-moderation/labs/07-32-dynamic-pricing-engine/` | Draft; runnable lab |
| `7.33` | Resume screening at scale | Governance-heavy AI | Governance and human review | `examples/governance-moderation/` | `examples/governance-moderation/labs/07-33-resume-screening/` | Draft; runnable lab |
| `7.34` | AI voice assistant | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/07-34-voice-assistant/` | Draft; runnable lab |
| `7.35` | Multi-agent workflow system | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/07-35-multi-agent-workflow-system/` | Draft; runnable lab |
| `7.36` | Real-time transcription | Real-time and event-driven AI | Cost and latency management | `examples/ai-gateway/` | `examples/ai-gateway/labs/07-36-real-time-transcription/` | Draft; runnable lab |
| `7.37` | Live streaming content moderation | Real-time and event-driven AI | Governance and human review | `examples/governance-moderation/` | `examples/governance-moderation/labs/07-37-live-streaming-content-moderation/` | Draft; runnable lab |

## How To Use This Matrix

This matrix drives implementation sequencing. When converting a stub blueprint to a full draft, work in this order:

1. Keep the blueprint document under `docs/blueprints/`. Do not move it.
2. Link the primary pattern from `docs/patterns/`.
3. Link the owning example. Confirm the example exists before linking.
4. Create a lab only when runnable code materially improves the learning outcome. A lab that adds code without adding clarity is not worth the maintenance cost.
5. Add a diagram package when the runtime flow or physical layout is non-obvious. Use the standard four-view format: logical, physical, runtime sequence, code-calling sequence.
6. Verify diagram package completeness with `python3 tools/check_diagram_packages.py`.
7. Regenerate local HTML reading files after any blueprint or diagram change:

```bash
python3 tools/generate_reading_html.py
```

Build remaining blueprint labs sequentially by ID, starting with the lowest pending item, unless a dependency or book chapter sequencing requires a different order.
