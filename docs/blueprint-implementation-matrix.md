# Blueprint Implementation Matrix

This matrix is the authoritative record of the 37 production AI blueprints in this repository. It tracks what has been built, what remains in draft, and how each blueprint connects to the learning path, the pattern library, the runnable examples, and the book manuscript.

Status definitions:

- `Stub` — a placeholder document exists, but the blueprint has not been fully drafted.
- `Draft` — a standalone blueprint document exists with requirements, architecture, runtime flow, and failure analysis.
- `Reference example` — the owning example demonstrates the main architecture family for this blueprint.
- `Runnable lab` — blueprint-specific runnable code exists under the owning example's `labs/` directory.

| ID | Blueprint | Learning Phase | Primary Pattern | Owning Example | Lab or Implementation | Status |
| --- | --- | --- | --- | --- | --- | --- |
| `BP-01` | AI coding agent | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/bp-01-ai-coding-agent/` | Draft; runnable lab |
| `BP-02` | Customer support chatbot | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/bp-02-customer-support-chatbot/` | Draft; runnable lab |
| `BP-03` | Enterprise document question answering | RAG and knowledge systems | RAG systems | `examples/enterprise-rag/` | `examples/enterprise-rag/labs/bp-03-enterprise-document-qa/` | Draft; runnable lab |
| `BP-04` | Code generation and review | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/bp-04-code-generation-and-review/` | Draft; runnable lab |
| `BP-05` | AI content moderation | Governance-heavy AI | Governance and human review | `examples/governance-moderation/` | `examples/governance-moderation/labs/bp-05-content-moderation/` | Draft; runnable lab |
| `BP-06` | Real-time AI recommendation | Real-time and event-driven AI | Cost and latency management | `examples/ai-gateway/` | `examples/ai-gateway/labs/bp-06-real-time-recommendation/` | Draft; runnable lab |
| `BP-07` | Multi-modal search | RAG and knowledge systems | RAG systems | `examples/enterprise-rag/` | `examples/enterprise-rag/labs/bp-07-multimodal-search/` | Draft; runnable lab |
| `BP-08` | Email assistant | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/bp-08-email-assistant/` | Draft; runnable lab |
| `BP-09` | Medical diagnosis assistant | Governance-heavy AI | Governance and human review | `examples/governance-moderation/` | `examples/governance-moderation/labs/bp-09-medical-diagnosis-assistant/` | Draft; runnable lab |
| `BP-10` | LLM-powered fraud detection | Governance-heavy AI | Governance and human review | `examples/governance-moderation/` | `examples/governance-moderation/labs/bp-10-llm-fraud-detection/` | Draft; runnable lab |
| `BP-11` | Unstructured document extraction | RAG and knowledge systems | RAG systems | `examples/enterprise-rag/` | `examples/enterprise-rag/labs/bp-11-unstructured-document-extraction/` | Draft; runnable lab |
| `BP-12` | Personalized learning assistant | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/bp-12-personalized-learning-assistant/` | Draft; runnable lab |
| `BP-13` | Automated code migration | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/bp-13-automated-code-migration/` | Draft; runnable lab |
| `BP-14` | Legal document review | RAG and knowledge systems | RAG systems | `examples/enterprise-rag/` | `examples/enterprise-rag/labs/bp-14-legal-document-review/` | Draft; runnable lab |
| `BP-15` | Conversational AI memory | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/bp-15-conversational-ai-memory/` | Draft; runnable lab |
| `BP-16` | Latency vs quality trade-offs | Core production AI platform | Cost and latency management | `examples/ai-gateway/` | `examples/ai-gateway/labs/bp-16-latency-vs-quality/` | Draft; runnable lab |
| `BP-17` | LLM caching strategies | Core production AI platform | AI gateway | `examples/ai-gateway/` | `examples/ai-gateway/labs/bp-17-llm-caching-strategies/` | Draft; runnable lab |
| `BP-18` | Rate limiting and cost management | Core production AI platform | Cost and latency management | `examples/ai-gateway/` | `examples/ai-gateway/labs/bp-18-rate-limiting-cost-management/` | Draft; runnable lab |
| `BP-19` | Failover and fallback | Core production AI platform | AI gateway | `examples/ai-gateway/` | `examples/ai-gateway/labs/bp-19-failover-fallback/` | Draft; runnable lab |
| `BP-20` | High availability and fault tolerance | Core production AI platform | Observability | `examples/ai-gateway/` | `examples/ai-gateway/labs/bp-20-high-availability-fault-tolerance/` | Draft; runnable lab |
| `BP-21` | Graceful degradation | Core production AI platform | AI gateway | `examples/ai-gateway/` | `examples/ai-gateway/labs/bp-21-graceful-degradation/` | Draft; runnable lab |
| `BP-22` | Multi-region AI deployment | Core production AI platform | Observability | `examples/ai-gateway/` | `examples/ai-gateway/labs/bp-22-multi-region-ai-deployment/` | Draft; runnable lab |
| `BP-23` | E-commerce AI search | RAG and knowledge systems | RAG systems | `examples/enterprise-rag/` | `examples/enterprise-rag/labs/bp-23-ecommerce-ai-search/` | Draft; runnable lab |
| `BP-24` | AI gateway and proxy | Core production AI platform | AI gateway | `examples/ai-gateway/` | Broad reference example | Draft; reference example exists |
| `BP-25` | Conflicting-source RAG | RAG and knowledge systems | RAG systems | `examples/enterprise-rag/` | `examples/enterprise-rag/labs/bp-25-conflicting-source-rag/` | Draft; runnable lab |
| `BP-26` | AI capacity planning | Core production AI platform | Cost and latency management | `examples/ai-gateway/` | `examples/ai-gateway/labs/bp-26-ai-capacity-planning/` | Draft; runnable lab |
| `BP-27` | Multi-tenant chatbot platform | Agentic systems | Multi-tenancy | `examples/agent-workflow/` | `examples/agent-workflow/labs/bp-27-multi-tenant-chatbot-platform/` | Draft; runnable lab |
| `BP-28` | Meeting summarizer at scale | Real-time and event-driven AI | RAG systems | `examples/enterprise-rag/` | `examples/enterprise-rag/labs/bp-28-meeting-summarizer/` | Draft; runnable lab |
| `BP-29` | Priority notification system | Real-time and event-driven AI | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/bp-29-priority-notification-system/` | Draft; runnable lab |
| `BP-30` | Cloud infrastructure anomaly detection | Real-time and event-driven AI | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/bp-30-cloud-anomaly-detection/` | Draft; runnable lab |
| `BP-31` | Financial document processing | RAG and knowledge systems | RAG systems | `examples/enterprise-rag/` | `examples/enterprise-rag/labs/bp-31-financial-document-processing/` | Draft; runnable lab |
| `BP-32` | Dynamic pricing engine | Governance-heavy AI | Governance and human review | `examples/governance-moderation/` | `examples/governance-moderation/labs/bp-32-dynamic-pricing-engine/` | Draft; runnable lab |
| `BP-33` | Resume screening at scale | Governance-heavy AI | Governance and human review | `examples/governance-moderation/` | `examples/governance-moderation/labs/bp-33-resume-screening/` | Draft; runnable lab |
| `BP-34` | AI voice assistant | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/bp-34-voice-assistant/` | Draft; runnable lab |
| `BP-35` | Multi-agent workflow system | Agentic systems | Agent orchestration | `examples/agent-workflow/` | `examples/agent-workflow/labs/bp-35-multi-agent-workflow-system/` | Draft; runnable lab |
| `BP-36` | Real-time transcription | Real-time and event-driven AI | Cost and latency management | `examples/ai-gateway/` | `examples/ai-gateway/labs/bp-36-real-time-transcription/` | Draft; runnable lab |
| `BP-37` | Live streaming content moderation | Real-time and event-driven AI | Governance and human review | `examples/governance-moderation/` | `examples/governance-moderation/labs/bp-37-live-streaming-content-moderation/` | Draft; runnable lab |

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
