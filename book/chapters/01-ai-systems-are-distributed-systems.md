# Chapter 1: AI Systems Are Distributed Systems

In 2023, a major US bank deployed an AI assistant to help relationship managers answer client questions about loan products. The demo was accurate. The first production incident arrived three weeks later. A client was quoted a rate that had been superseded two days earlier. The model had no way to know. The application had no retrieval layer, no freshness check, no audit record of which data informed the answer, and no policy gate that could have caught a stale response before it left the building. The compliance team spent six weeks reconstructing what happened.

The model was not broken. The system was.

This pattern repeats across every industry moving AI from prototype to production. A team ships a model call. It works. Then the same design — unchanged — starts carrying responsibilities it was never built to handle: tenant isolation, policy enforcement, evidence retrieval, output validation, cost governance, audit trails, and human review. Each of those is a distributed systems problem. None of them are solved by a better prompt.

This chapter builds the mental model that the rest of the book returns to. We will start with the design every team builds first, see precisely where it breaks under production load, and add one control at a time until we arrive at the shape that production AI systems actually require.

## The Naive Approach

The first version is small and coherent. A user sends a request. The application builds a prompt. The model returns text. The application displays the answer.

Let us look at this design before we critique it.

Figure 1-1. The naive design: the application calls the model provider directly.

```text
User request
     |
     v
 Application
     |
     v
    LLM
     |
     v
   Answer
```

As shown in Figure 1-1:

1. The application owns the entire request path.
2. The model is called directly with no intermediate service.
3. The answer is returned as untyped text.
4. There is no policy check, no retrieval layer, no validation step, no audit record, and no fallback path.

For a proof of concept with a single team and no sensitive data, this is the right design. It is fast to build, easy to reason about, and sufficient to demonstrate value.

The problem is not the design. The problem is what happens when this shape goes to production without changing.

Why it fails in production:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| No policy gate | Critical | Content reaches the model before inspection | Regulated or sensitive data can leave the organization |
| No audit trail | Critical | The response has no complete trace | Compliance reconstruction takes weeks, not minutes |
| No identity boundary | High | Prompts carry no shared tenant or user contract | Access rules diverge across teams; isolation breaks |
| No retrieval control | High | The model answers from training data only | Answers become stale; citations are impossible |
| No output validation | High | The model returns untyped text | Downstream systems cannot safely parse the response |
| No deterministic routing | Medium | Each team selects the model independently | Cost, latency, and quality diverge across applications |
| No evaluation path | Medium | Quality is assessed manually, after users notice | Regressions accumulate before any team acts |

Two of these failures — no policy gate and no audit trail — are not engineering inconveniences. In regulated industries, they are compliance violations. A financial services firm that cannot reconstruct which model, which version, which data, and which policy produced a client-facing answer is exposed. A healthcare organization that sends patient context to an external model provider without a data classification check has a different kind of problem entirely.

The naive design is not a mistake. It is the natural starting point. The failure is carrying it past the point where the system starts making decisions that matter.

The most urgent gap is the one with the highest consequence: the model is directly reachable from product code, with no inspection between the application and the provider.

## Step 1: Add a System Boundary

Let us look at what changes when we stop treating the model provider as the application boundary.

The first production control is a shared service that owns all model access. Product applications send structured requests to this service. The service runs policy before the provider is ever called. It controls routing. The provider sits behind an adapter the application never touches directly.

Figure 1-2. An AI gateway sits between every application and every model provider.

```text
Application A --|
Application B --|-->  AI Gateway  -->  Policy  -->  Router  -->  Provider
Application C --|
```

As shown in Figure 1-2:

1. No application calls the model provider directly.
2. The gateway receives a structured request carrying identity, tenant, and application context.
3. Policy runs before any provider is invoked — every time, for every application.
4. Routing is a platform decision, not an application decision.
5. The provider sits behind an adapter. Applications never see provider-specific contracts.

This is the first structural shift in the book. The model call is now late in the flow. It happens only after identity has been established, policy has approved the request, routing has selected the appropriate provider, and budget has been checked. The gateway does not make the system smarter. It makes the system governable.

Every major cloud provider has converged on this pattern. AWS Bedrock, Azure AI Foundry, and Google Vertex AI all expose model access through a managed gateway layer — not because it makes individual calls faster, but because it is the only way to enforce consistent policy, routing, and observability across an organization with multiple teams and multiple use cases.

The gateway gives us control over who reaches the model and under what conditions. It does not give us knowledge. A relationship manager asking about a client's current loan balance, a support agent asking about last week's policy change, or a clinician asking about a patient's current medications — none of these can be answered from model training data alone. The system needs evidence.

## Step 2: Add Context and Evidence

Let us trace what happens to a request that requires facts the model does not have.

Those facts may live in document repositories, customer records, policy databases, clinical systems, or operational telemetry. The system must retrieve them, filter them by what the requesting user is authorized to see, and supply only the permitted evidence to the model.

Figure 1-3. A retrieval layer fetches, filters, and supplies evidence before the model is called.

```text
User request
     |
     v
Application --> AI Gateway --> Retrieval --> Authorization filter --> Allowed evidence
                                                                            |
                                                                            v
                                                                      Model response
```

As shown in Figure 1-3:

1. The request enters through the application and passes through the gateway.
2. Retrieval loads candidate evidence from indexed sources.
3. Authorization removes any evidence the requesting user is not permitted to see.
4. The model sees only the filtered, permitted evidence.
5. The response can cite the source documents that informed the answer.

This is where most AI systems quietly become distributed systems.

Retrieval is not a helper function attached to a prompt. It is a subsystem with its own data model, its own indexes, its own permission scheme, its own freshness requirements, its own failure modes, and its own audit obligations. When retrieval fails silently — returning stale documents, omitting evidence the user is entitled to see, or including evidence they are not — the model produces a confident answer based on bad inputs. The model has no way to know. The user has no way to know. Only the audit trail, if it exists, can reconstruct what happened.

The bank incident described in the opening is a retrieval failure, not a model failure. The model answered accurately given what it was shown. It was shown the wrong thing.

The answer can now be grounded in evidence the caller is authorized to see. But some systems do more than answer questions. They make decisions, take actions, and coordinate work.

## Step 3: Add State, Tools, and Review

Let us look at what the architecture must control when the AI system acts rather than responds.

Some systems approve loan applications, route insurance claims, generate and commit code, create and assign tickets, moderate content at scale, or coordinate multiple agents working in parallel across long-running workflows. At that point, the architecture must govern not just what the model says, but what the system does — and whether a human should review the decision before it takes effect.

Figure 1-4. An action-oriented system requires policy, planning, tool contracts, state, audit, and human review.

```text
Request
   |
   v
Policy --> Planner --> Tool contracts
              |              |
              v              v
            State          Audit
              |
              v
       Review when required
```

As shown in Figure 1-4:

1. Policy still runs before any planning or tool execution begins.
2. The planner decomposes the request into explicit, schedulable units of work.
3. Every tool sits behind a typed contract with authorization rules and side-effect boundaries.
4. State records what has happened so the system can resume, retry, or roll back.
5. Audit records the full decision path — inputs, intermediate steps, outputs, and review outcomes.
6. Human review intercepts cases the system should not decide autonomously.

This is why agentic systems are not prompt-engineering problems at a larger scale. The engineering difficulty is dependency scheduling, safe and idempotent retries, tool authorization, state machine design, conflict detection, and routing the right decisions to human review at the right moment — before the action, not after.

These are the same problems that distributed workflow systems have solved for decades. AI adds a probabilistic planning layer on top. The deterministic controls underneath must be just as rigorous.

Whether the system answers a question, retrieves and synthesizes evidence, or plans and executes a multi-step workflow, the same control points appear at every layer. Let us now name them together.

## The Production Shape

Let us look at the complete architecture we have been building toward. Five figures have shown it in parts. Figure 1-5 shows it as a whole.

Figure 1-5. The production shape: every AI system runs through the same five control stages.

```text
Request
   |
   v
Boundary --> Policy --> Context --> Model or Tools
                                         |
                                         v
                                  Validation --> Audit --> Response
```

As shown in Figure 1-5:

1. The boundary normalizes identity, tenant, application scope, and idempotency before anything else runs.
2. Policy decides what is permitted — data classification, model tier, workflow risk, review requirements — before any expensive work begins.
3. Context systems retrieve the facts, memory, or tool state the model or workflow will need, filtered to what the caller can see.
4. The model or tool executes inside controlled boundaries with typed input and output contracts.
5. Validation checks the result. Audit records it. The system returns a typed answer, a denial with reason, a degraded fallback, or a review-pending state.

This is the core mental model for the book. Every chapter that follows — RAG pipelines, agentic workflows, content moderation, regulated AI, multi-region platforms — is a variation on this shape. The components change. The control sequence does not.

An AI system is not a model call with utilities attached. It is a distributed system where probabilistic model behavior is wrapped by deterministic services that enforce policy, supply evidence, validate output, and record everything that happened.

## Production Runtime Flow

Let us walk through a complete production request from entry to response.

1. The request enters through an application or API surface.
2. The boundary normalizes identity, tenant, application, and idempotency key. Duplicate requests are detected and short-circuited here.
3. Policy checks authorization, data classification, allowed model tier, workflow risk, and whether human review is required before or after execution.
4. Context systems retrieve documents, memory, or tool state. Authorization filters remove anything the caller is not permitted to see.
5. Routing selects the model, provider, and fallback path. Budget and rate limits are enforced before any provider work begins.
6. The model or tool executes through an adapter. Output is validated for schema conformance, safety conditions, citation support, and policy compliance.
7. Audit records are written — inputs, routing decisions, output, validation result, latency, and cost. The response returns as a typed result, a denial, a degraded fallback, or a review-pending state.

The exact components change by system. The sequence does not. A system that skips step 3 has no policy enforcement. A system that skips step 7 has no audit trail. Both omissions are recoverable in a prototype. Neither is acceptable in production.

## Key Design Decision: Direct Model Calls or a Shared Control Plane

Every organization building AI at scale faces the same early decision: do product teams call model providers directly, or does all model access route through a shared control plane?

Let us examine both options honestly.

Option A: Direct model calls

Pros:
- Fast to prototype. A team can reach a provider with a few lines of code.
- No dependency on a platform team to ship.
- Easy to understand in isolation.

Cons:
- Every team reimplements policy, routing, and audit independently. The implementations diverge.
- Provider API keys spread across applications, repositories, and CI pipelines.
- Cost attribution is difficult. No one can answer what the organization spent on AI last month by product or by tenant.
- Fallback behavior differs by team. A provider outage triggers as many incident responses as there are applications.
- Audit and evaluation are added reactively, after the first serious incident.
- A provider migration — model deprecation, pricing change, or capability shift — requires changes in every application that calls the old provider directly.

Option B: Shared AI control plane

Pros:
- One boundary owns all provider access, credentials, and adapter contracts.
- Policy, routing, budget, telemetry, and audit are consistent across every application.
- Product teams build against a stable internal contract. Provider changes are absorbed by the platform, not by product teams.
- Fallback, degraded behavior, and provider health monitoring are designed once and apply everywhere.
- A complete audit trail for every AI-assisted decision is available by default.

Cons:
- The platform team must build, operate, and evolve the gateway. It becomes infrastructure.
- Every application must adopt the shared request and response contract.
- Gateway reliability enters every product's reliability story. A gateway outage affects all AI features simultaneously.
- Some product-specific routing or policy logic will need extension points the platform must support.

For a single team building a prototype, direct model calls are the right choice. For an organization with multiple teams, sensitive data, regulated use cases, or meaningful AI spend, a shared control plane is not optional — it is the only way to enforce consistent policy and maintain a coherent audit posture.

There is no universal threshold. But most organizations discover they needed the control plane earlier than they built it. The cost of retrofitting policy, audit, and routing controls across six applications that have already shipped is significantly higher than building the platform before the third application is written.

## Back-of-the-Envelope

Let us size a realistic mid-scale deployment to see where the pressure points appear.

Assume an organization has six product teams using AI features across three business units.

| Item | Assumption |
| --- | --- |
| Product applications | 6 across 3 business units |
| Peak request rate | 200 requests per second across all applications |
| Average prompt size | 2,000 input tokens |
| Average response size | 700 output tokens |
| Model latency | 2.5 seconds p95 |
| Gateway overhead target | under 30 ms p95 — less than 1.2% of model latency |
| Audit writes | one terminal event per request, retained for 7 years in a regulated context |
| Monthly token volume | approximately 500 million tokens at 5% average of peak load |
| Monthly cost exposure | roughly $15,000–$40,000 depending on model tier, before caching |

At this scale, three problems emerge that do not exist at prototype size.

First, cost attribution. Half a million dollars per year in model spend with no tenant-level breakdown is not a business problem — it is a governance failure. Finance will ask. The answer must exist.

Second, audit retention. Seven years of audit records at one event per request at 200 RPS peak is a storage and retrieval design problem. It cannot be solved retroactively.

Third, provider concentration. Six applications calling a single provider directly means a provider outage affects all six simultaneously, with six different on-call engineers discovering the failure at different times. A shared control plane with provider health monitoring and fallback routing converts six incidents into one.

These are not scaling problems. They are organizational design problems that become visible at scale.

## The Decision We Almost Got Wrong

The tempting decision was treating the first working model call as the system architecture.

It looked correct. The user experience was already visible: the application sent a prompt and received a useful, accurate answer. The team had validated the model. The prompt engineering was solid. Shipping felt justified.

The failure appeared four months later during a compliance review. The reviewer asked three questions: which model produced this answer, what data did it use, and was that data classified as permitted for external processing? We could not answer any of them. The audit trail did not exist. The data classification check had never been built. The model version had not been logged.

The non-obvious problem was that the model response was the visible artifact, but the system boundary — identity, policy, classification, audit — was what everything downstream depended on. By the time we needed it, the application had grown around the direct call. Adding a gateway meant changing the contract that six other services had already built against.

We rebuilt it. It took eleven weeks. The gateway-first approach would have taken three.

We changed the design by making policy, routing, validation, and audit explicit, ordered steps that run before and after the provider — not wrappers added later to a call that was already embedded.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Gateway API, data classification check,       |
|             typed response contract, audit log with       |
|             model version and input hash                  |
| Defer this: Multi-provider routing, semantic cache,       |
|             automated evaluation dashboard                |
| Skip this:  Autonomous tool use without a policy boundary |
| Risk accepted: Manual review for edge cases; single       |
|             provider without automated fallback           |
+------------------------------------------------------------+
```

The minimum viable version is not a full AI platform. It is the smallest set of controls that prevents the two most consequential failures: sending unclassified data to an external model, and being unable to reconstruct what happened when something goes wrong.

Eight weeks of platform work at the start avoids months of compliance reconstruction later. The organizations that skip it do not avoid the cost. They defer it to a worse moment.

## Reference Code

Start with `examples/ai-gateway/app/service.py`. The `GatewayService.handle()` method shows the full control sequence in one place: identity, policy, routing, budget, cache, provider call, validation, and audit. The provider is not invoked until every earlier step has passed.

To see retrieval and authorization working together, read `EnterpriseDocumentQaService.answer()` in `examples/enterprise-rag/labs/07-03-enterprise-document-qa/app/service.py`. It shows idempotency, policy, ACL filtering, citation resolution, freshness checks, and audit before a single answer leaves the service.

To see state, tools, and human review working together, read `MultiAgentWorkflowService.run()` in `examples/agent-workflow/labs/07-35-multi-agent-workflow-system/app/service.py`.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-01`.

## Wrap Up

After this chapter, the system can:

- be described as a distributed system with five named control stages, not a model call with wrappers
- separate application code from model-provider access through a shared control plane
- identify which failures are compliance risks and which are engineering inconveniences
- explain why RAG pipelines, agentic workflows, content moderation, and evaluation harnesses all share the same underlying control shape
- justify the gateway-first investment to a team that has not yet felt the cost of skipping it

It still cannot:

- define the full reusable architecture pattern in enough detail to implement each control point
- decide which controls belong in the gateway, the workflow service, or the policy engine
- explain how deterministic controls should wrap probabilistic model behavior at each layer

Those are the jobs of the next three chapters.

Design principle:

Every production AI application is a distributed system first. The model is one component inside it, not the system itself.
