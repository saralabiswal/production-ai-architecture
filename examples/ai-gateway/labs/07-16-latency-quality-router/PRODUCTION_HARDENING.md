# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates the control flow for latency-quality trade-offs. A production router needs stronger implementation choices around route policy, provider benchmarking, latency budgets, evaluation, cost, and operations.

Reference code sketch: [production_reference.py](production_reference.py)

Cloud provider adapter examples:

- [AWS Bedrock Converse adapter](app/providers/aws_bedrock.py)
- [OCI Generative AI chat adapter](app/providers/oci_generative_ai.py)

## Route Policy

- Store route profiles in a signed, versioned policy bundle.
- Require review and rollback metadata for route changes.
- Separate task profile, risk tier, data classification, provider region, and quality tier.
- Include policy version in response metadata, audit events, cache keys, and evaluation reports.

Best production option: keep route policy outside application code. Publish reviewed route-policy snapshots to online routers and use deterministic selection at request time.

## Latency Budgeting

- Track stage budgets for cache, retrieval, reranking, model call, validation, audit, and fallback.
- Reserve latency for required safety and audit work.
- Skip optional work before skipping required policy or validation work.
- Move deep work to asynchronous queues when it cannot fit in the synchronous budget.

Best production option: make latency budget allocation an explicit service or library shared by gateway, RAG, agent, and moderation systems.

## Provider Benchmarking

- Continuously measure provider/model latency, quality, error rate, timeout rate, and cost.
- Benchmark by task type, not only by generic prompt quality.
- Feed benchmark results into route policy proposals.
- Use canary rollout for route changes.
- Keep provider-specific API fields, retries, timeouts, guardrails, and metadata in adapters instead of the router service.
- Track Bedrock `converse()` and OCI `chat()` latency separately from total router latency.

Best production option: use a provider-neutral route policy, but keep cloud-specific request construction, SDK clients, retry behavior, and response normalization inside provider adapters.

## Cloud Provider Integration

- AWS Bedrock routes should map route policy to `modelId`, `inferenceConfig`, optional `performanceConfig`, optional `guardrailConfig`, and non-sensitive `requestMetadata`.
- OCI Generative AI routes should map route policy to `ChatDetails`, `OnDemandServingMode`, `GenericChatRequest`, metadata, and `opc_request_id`.
- Provider adapters should normalize output text, citations, token usage, latency, finish reasons, and provider request IDs into the platform response and audit model.
- Provider adapters should not own tenant policy, cost policy, cache policy, validation policy, or fallback policy. Those remain router responsibilities.
- Fake-client tests should pin request shapes so cloud SDK upgrades do not silently change production behavior.

## Caching

- Scope cache keys by tenant, app, profile, model route, prompt hash, policy version, schema version, and data classification.
- Use short time-to-live values for source-grounded answers.
- Do not cache regulated or high-risk payloads unless policy explicitly permits it.
- Record cache hit rate, stale-answer rate, and quality regressions.

## Validation

- Use schema validation for every route.
- Require citations for grounded enterprise answers.
- Add unsupported-claim checks for retrieval-based answers.
- Route high-impact or low-confidence outputs to review.
- Keep validation failures visible through reason codes.

## Evaluation

- Maintain golden datasets per task profile and risk tier.
- Track quality, groundedness, citation accuracy, latency, cost, and degradation rate.
- Compare candidate route policies against a baseline before rollout.
- Block rollout when latency improves by reducing required quality controls.

## Operations

- Monitor latency by stage, profile, route, provider, tenant, and app.
- Alert on provider timeout spikes, audit write failures, route-policy regressions, and cost spikes.
- Page only for user-impacting error-budget burn or safety risk.
- Send low-severity quality drift to evaluation review instead of incident response.
