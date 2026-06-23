# Chapter 2: The Core Production AI Architecture Pattern

An insurance company builds five AI systems in eight months. A claims triage assistant. An internal policy Q&A tool. A fraud detection workflow. A customer communication agent. An evaluation dashboard for model quality. Each ships on schedule. Each works in isolation.

Then the CTO asks a question no one can answer: "If we need to change our data retention policy, which of these systems does it affect and how do we verify the change took effect?"

Six weeks later, the answer is still incomplete. Not because the systems are broken. Because each team designed its own version of policy enforcement, its own audit format, its own request contract, and its own idea of what a terminal event looks like. Five working systems. No shared architecture.

This chapter names the pattern that makes AI systems coherent at organizational scale. It is a seven-stage lifecycle that every production AI feature — RAG pipeline, agentic workflow, content moderation, evaluation harness — runs through in the same order. The stages differ in emphasis. The sequence does not change.

## The Naive Approach

The naive architecture is not one bad design. It is five reasonable teams solving the same problem independently, each making locally sensible choices that collectively produce an organization that cannot answer basic operational questions.

Let us look at what that produces.

Figure 2-1. Five teams, five architectures, no shared lifecycle.

```text
Claims assistant  -> Prompt builder -> LLM       -> Answer
Policy Q&A        -> Search + embed -> LLM       -> Answer
Fraud detection   -> Feature eng.   -> Classifier -> Score
Comms agent       -> Planner        -> Tools      -> Action
Evaluation        -> Test runner    -> Report
```

As shown in Figure 2-1:

1. Each product owns its entire AI path from request to response.
2. Each team chooses its own request shape, policy checks, and response format.
3. Context, tools, moderation, and evaluation are treated as independent systems with no shared contracts.
4. No shared lifecycle defines where identity runs, where policy enforces, where audit writes, or where evaluation samples.

This is fast to build. The first system ships in days. The second in a week. By the fifth, the organization has five different answers to every operational question.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| No shared audit contract | Critical | Each team invents its own event schema | A policy change cannot be verified across systems without weeks of manual work |
| No shared policy enforcement point | Critical | Policy logic is embedded in each application | A regulatory change requires five separate deployments with no single verification |
| No shared identity and tenant contract | High | Each system uses its own caller identity model | Tenant isolation cannot be audited or guaranteed across products |
| No shared context authorization | High | Each team builds its own ACL checks | Evidence the user cannot see may reach the model in some systems but not others |
| No shared response types | High | Each system returns its own response shape | Downstream integrations break when behavior changes in one system |
| No shared cost attribution | Medium | Each system tracks spend differently or not at all | AI cost cannot be allocated by product, tenant, or risk tier |
| No shared evaluation contract | Medium | Each system samples quality differently | Quality regressions in one system are invisible to the organization |

Each of these failures is manageable in one system. Across five, they compound. When the retention policy question arrives, answering it requires reading five codebases, five audit formats, and five deployment histories. That is not an engineering problem. It is an organizational design problem that was created when the first team shipped without a shared pattern to follow.

Each team made sensible local choices. The failure is the absence of shared architecture, not the presence of bad code.

The first thing to fix is also the least visible: before any AI work runs, every request needs the same normalized identity.

## Step 1: Add a Shared Request Boundary

Let us look at what changes when every AI feature starts from the same normalized request.

A shared request boundary does not mean one service that handles every AI task. It means every request — regardless of which system handles it — carries the same fields: tenant, user, application, task type, risk tier, request ID, and idempotency key. These fields are set by the caller and verified at the boundary before anything else runs.

Figure 2-2. A shared request contract gives every system the same operational identity.

```text
Claims request   --|
Policy request   --|-->  Shared request boundary  -->  Normalized internal contract
Agent request    --|
Moderation event --|
```

As shown in Figure 2-2:

1. Every incoming request carries tenant, user, application, task type, risk tier, request ID, and idempotency key.
2. The boundary authenticates the caller and verifies the fields before passing the request further.
3. The idempotency key lets the system detect and short-circuit duplicate requests before work begins.
4. The normalized internal contract is what every downstream control — policy, routing, audit — receives.

This boundary appears differently across the five reference implementations. The AI Gateway uses `GatewayRequest` with identity headers. Enterprise RAG carries user groups, classification metadata, and filters. Agent Workflow carries a goal, tenant context, risk metadata, and idempotency key. Governance Moderation carries content, channel, tenant, user, and content ID. The Evaluation Harness carries golden cases and candidate outputs.

The names differ. The pattern is the same: production AI requests need operational identity before intelligence begins.

The boundary normalizes who is asking. It does not yet decide what they are allowed to do.

## Step 2: Add Policy, Budget, and Route Decisions

Let us trace what happens after the request is normalized but before any expensive work begins.

Deterministic controls must run in a fixed order before the system commits resources. Policy decides whether the work is permitted. Budget reserves capacity. Routing chooses the execution path.

Figure 2-3. Policy, budget, and routing run before any model, tool, or retrieval work.

```text
Normalized request
        |
        v
  Identity + tenant check
        |
        v
    Policy check
        |
        v
  Budget + rate check
        |
        v
    Route decision
```

As shown in Figure 2-3:

1. Identity and tenant checks bind the request to an allowed caller and scope.
2. Policy decides whether the work is permitted, denied, or held for review — before any provider is called.
3. Budget and rate checks run before cost is incurred. The system does not discover a budget is exhausted after the provider responds.
4. Routing selects the model, retrieval depth, tool path, timeout, cache behavior, fallback, and whether the request runs synchronously, asynchronously, or routes to human review.

The sequence is not arbitrary. If policy runs after retrieval, restricted evidence may already have moved. If budget runs after provider invocation, the cost has already been incurred. If routing ignores risk tier, a fast low-cost path may serve a workflow that requires validation and human review.

In the AI Gateway blueprint, route selection depends on quality tier, risk tier, latency budget, cost budget, provider health, and model allowlists. In the rate limiting and cost blueprint, budget is reserved before provider access. In the latency-quality blueprint, task risk profiles decide whether a request gets a fast model, deeper retrieval, async execution, degraded response, or human review — before the model is called.

This is the point where AI architecture starts to look like platform architecture. Policy is not a model call. Routing is not a prompt. Budget is not a best-effort check. All three must be deterministic, ordered, and observable.

Now the request is allowed and routed. The next question is what evidence and state it needs.

## Step 3: Add Context and Execution Paths

Let us look at what the system needs before the model or tool can do useful work.

Context is broader than retrieval. It includes documents, memory, user state, tool state, workflow state, policy facts, and evaluation history. The type of context depends on the system. The rule for loading it does not: context loads only after the request boundary and policy have run.

Figure 2-4. Context loads under policy control. Execution runs through typed adapters.

```text
Allowed and routed request
          |
          v
    Context layer
          |
    +-----+------+----------+
    |     |      |          |
    v     v      v          v
 Docs  Memory  Tools  Workflow state
          |
          v
   Authorization filter
          |
          v
    Execution layer
          |
    +-----+------+----------+
    |     |      |          |
    v     v      v          v
  Model  Tool  Classifier  Planner
```

As shown in Figure 2-4:

1. Context loads only after the request boundary and policy have run. No context loads for a denied request.
2. Every context source — retrieval, memory, tool state, workflow state — applies its own authorization filters before returning data.
3. The authorization filter removes anything the calling user is not permitted to see before execution begins.
4. Execution runs through typed adapters: a model call, a tool invocation, a classifier, a planner step, or some combination.

Enterprise RAG makes this boundary concrete. The service retrieves candidate chunks, filters by metadata and ACL groups, removes chunks the user cannot access, checks freshness and source conflicts, and only then composes an answer from the permitted cited evidence. The model never sees unauthorized evidence. It is not trusted to filter on its own.

Agent Workflow shows the same pattern for action. The planner builds a task graph. The scheduler runs dependency-ready tasks. Every tool call goes through a typed contract with authorization rules and side-effect boundaries. Conflicts route to human review before the action completes.

Governance Moderation shows the pattern without generative output. A classifier produces signals. Policy turns those signals into an action on a defined ladder. Review handles borderline or high-impact cases. Audit preserves the full evidence packet — not just the outcome.

The execution layer is one stage inside the architecture. It is not the architecture itself.

The model has returned a result. That result still has to pass through the exit controls before it leaves.

## Step 4: Add Validation, Audit, and Evaluation

Let us trace what happens between the execution result and the response the caller receives.

A production AI system is not finished when the model or tool returns. The result must be checked, recorded, and sampled for quality evaluation.

Figure 2-5. Every result passes through validation, audit, and evaluation sampling before it leaves.

```text
Execution result
       |
       v
  Validation
       |
   +---+---+--------+----------+
   |   |   |        |          |
   v   v   v        v          v
Schema Safety Citations Confidence Policy
       |
       v
 Audit + telemetry
       |
       v
Evaluation sampling
       |
       v
  Typed response
```

As shown in Figure 2-5:

1. Validation checks the result before it is allowed to leave the system.
2. Audit records the decision path: route taken, policy version applied, model or tool metadata, input and output hashes, reason codes, and trace ID.
3. Telemetry records latency by stage — routing, retrieval, model, validation — plus token usage and cost.
4. Evaluation sampling selects a fraction of completed requests for offline quality checking.
5. The caller receives a typed response: completed, denied, degraded, no answer, waiting for review, failed, or accepted for async processing.

Evaluation is part of the lifecycle, not a separate quality activity. When a route profile changes, a retrieval index changes, a prompt changes, or a policy version changes, the evaluation sample is what detects behavior drift before users report it. The Evaluation Harness runs golden cases, checks expected terms and citations, detects groundedness failures, and enforces release gates. The same mechanisms apply to production sampling.

The insurance company's CTO question — "which systems does the retention policy change affect?" — is answerable only if this stage exists. The audit record names the policy version. The telemetry names the model. The evaluation sample shows whether behavior changed after the deployment.

Now all four stages are in place. Let us name the complete pattern.

## The Reusable Pattern

Let us look at the full lifecycle as a single diagram.

Figure 2-6. The core production AI architecture pattern: seven stages, one sequence.

```text
Request
   |
   v
Boundary --> Policy --> Context --> Execution --> Validation
                                        |              |
                                        v              v
                                   Model/Tool      Typed result
                                        |
                                        v
                            Audit + Telemetry + Evaluation --> Response
```

As shown in Figure 2-6:

1. Boundary normalizes the request and binds operational identity before any work begins.
2. Policy decides what is permitted — data classification, model tier, workflow risk, review requirements.
3. Context loads the evidence and state the caller is authorized to use.
4. Execution runs the model, tool, classifier, or planner through typed adapters.
5. Validation checks the result before it leaves.
6. Audit, telemetry, and evaluation record what happened and make later improvement possible.
7. The caller receives a typed response with a known outcome state.

Different systems emphasize different stages. A gateway emphasizes policy, routing, budget, and provider access. A RAG system emphasizes context authorization, freshness, citations, and no-answer behavior. An agent workflow emphasizes planning, tool contracts, state, and human review. A moderation system emphasizes classifier signals, action ladders, queues, and appeals. An evaluation harness emphasizes golden cases, groundedness checks, and release gates.

The stages emphasized differ. The sequence does not change. That is what makes the pattern reusable.

## Implementation Map

The five reference implementations each demonstrate the pattern from a different angle.

Let us look at how each one maps to the lifecycle.

| Reference Example | Lifecycle Emphasis | Primary Code Path |
| --- | --- | --- |
| AI Gateway | Boundary, policy, routing, budget, provider access, fallback, audit | `examples/ai-gateway/app/service.py` |
| Enterprise RAG | Context authorization, freshness, citations, no-answer behavior, audit | `examples/enterprise-rag/app/service.py` |
| Agent Workflow | Planning, tool contracts, state, idempotency, human review, audit | `examples/agent-workflow/app/service.py` |
| Evaluation Harness | Golden cases, groundedness, citation checks, release gates, quality reports | `examples/evaluation-harness/app/service.py` |
| Governance Moderation | Classifier signals, policy actions, review queues, appeals, audit evidence | `examples/governance-moderation/app/service.py` |

Reading these five files in sequence shows the same lifecycle implemented five times, in five different domains, under five different operational constraints. The boundary looks different. The policy checks different fields. The execution layer calls different backends. The audit records different event types. The pattern is the same.

## Production Runtime Flow

Let us walk through a complete production AI request from entry to response.

1. The application sends a typed request carrying tenant, user, application, task type, risk tier, request ID, and idempotency key.
2. The boundary authenticates the caller, normalizes the request into an internal contract, and checks whether the idempotency key already has a terminal result.
3. Policy checks scopes, tenant rules, data classification, allowed model tiers, allowed tools, and whether the request requires human review before or after execution.
4. Budget and rate controls check capacity and reserve resources before any provider work begins.
5. The route planner selects model, retrieval depth, tool path, timeout, cache behavior, fallback, and async or review routing based on the task profile.
6. Context systems load documents, memory, tool state, or workflow state. Authorization filters remove anything the caller cannot see.
7. Execution runs the model, tool, classifier, or planner through an adapter. The adapter isolates the provider contract from the application contract.
8. Validation checks the result for schema conformance, safety, citation support, confidence thresholds, and policy compliance.
9. Audit records the decision path, policy version, route taken, model metadata, input and output hashes, latency by stage, and cost.
10. Evaluation sampling selects eligible responses for offline quality review.
11. The response returns as a typed outcome: completed, denied, degraded, no answer, waiting for review, failed, or accepted for async processing.

This flow should be recognizable in every AI feature the organization ships. If it is not, that is where the next incident will be hardest to reconstruct.

## Key Design Decision: One Platform or One Pattern

Every organization that builds more than two AI features faces this choice: centralize every AI control into one shared platform service, or define a shared pattern that multiple services implement independently.

Let us look at both options honestly.

Option A: One central AI platform service

Pros:
- One place to enforce provider access, routing policy, budget, audit, and telemetry.
- Product teams integrate with one stable API.
- Provider changes and model migrations are absorbed by the platform team, not product teams.
- Cost reporting and incident response have one owner.

Cons:
- The platform can become a bottleneck for domain-specific behavior.
- RAG evidence rules, moderation appeals, and agent tool state may not fit one generic request API cleanly.
- Product teams may route around the platform when it cannot express their workflows.
- A central platform outage affects every AI feature simultaneously unless availability is designed carefully.

Option B: Shared pattern, platform-owned control services

Pros:
- Policy, routing, budget, audit, and evaluation concepts stay consistent without requiring one universal request shape.
- Domain services own their own context, workflow state, and side effects.
- RAG, agent, moderation, and evaluation systems evolve independently without forcing a lowest-common-denominator API.
- The platform provides shared gateways, policy stores, route registries, audit schemas, and evaluation contracts — not one monolithic service.

Cons:
- Teams need stronger architecture discipline to follow the shared pattern.
- Shared contracts must be documented, versioned, and tested across teams.
- Cross-system traces and audits require common IDs and event schemas enforced by convention, not by a single service boundary.
- Governance reviews must verify each implementation follows the pattern. That verification cannot be automated as easily.

For most organizations, Option B produces a more durable architecture. The gateway centralizes model access and platform-level controls. Domain workflow services own domain context, state, and side effects. The shared pattern — not a shared service — is what keeps them coherent.

The organizations that choose Option A often discover that their central platform cannot express what their RAG system needs for freshness enforcement, or what their agent workflow needs for checkpointing, or what their moderation system needs for appeals. They end up building Option B anyway, from inside Option A.

## Back-of-the-Envelope

Let us size an organization with five AI product surfaces to see where the shared pattern earns its cost.

| Item | Assumption |
| --- | --- |
| Product surfaces | 5: claims triage, policy Q&A, fraud detection, comms agent, evaluation |
| Peak interactive traffic | 80 requests per second across real-time surfaces |
| Fast route target | 300 ms p95 for classification and low-latency tasks |
| Standard route target | 3 seconds p95 for assistant responses |
| Grounded route target | 6 seconds p95 for retrieval plus answer validation |
| Boundary and policy overhead | under 50 ms p95 — under 1.7% of the standard route budget |
| Audit volume | one terminal event per request, one per side-effecting tool action |
| Audit retention | 7 years for regulated insurance workflows |
| Evaluation sample rate | 1–3 percent of eligible completed requests reviewed offline |
| Review queue target | under 15 minutes median age for high-risk items |

At this scale, three things become clear that are invisible at prototype scale.

First, boundary and policy overhead at 50 ms p95 is cheap. A standard model call costs 3,000 ms. The shared lifecycle adds less than 2 percent overhead while giving the organization a single answer to every operational question.

Second, audit retention at 7 years across five surfaces with 80 RPS peak is a storage and retrieval design problem that cannot be solved retroactively. The schema must be defined before the data accumulates, not after.

Third, an evaluation sample rate of 1–3 percent at 80 RPS generates roughly 70,000 to 200,000 samples per day across the five surfaces. That is enough data to detect a quality regression within hours of a deployment, if the evaluation harness is designed to consume it.

The shared pattern is not overhead. It is what makes those numbers observable.

## The Decision We Almost Got Wrong

The tempting decision was to make the AI gateway the entire AI platform.

It looked correct. The gateway already had identity, policy, routing, budget, provider access, fallback, and audit. It was the natural place to add everything else.

The failure appeared when three systems asked for things the gateway could not provide cleanly. Document Q&A needed source freshness checks and per-chunk ACL filters that depended on the user's group membership at query time — state the gateway did not own. The agent workflow needed tool checkpoints and task graph state that persisted across retries — state that did not belong in a stateless gateway. Moderation needed appeals workflows with reviewer evidence packets and escalation paths tied to content reputation — a domain model the gateway had no reason to understand.

The non-obvious problem was that the gateway owns platform controls and the domain services own domain state. Those are different things. Forcing domain state into the gateway created a service that was both too big and too generic — too big because it tried to own context that only domain services understood, too generic because it could not express the specifics that each domain required.

We changed the design by separating the concern clearly. The gateway owns model access, deterministic platform controls, provider routing, budget enforcement, and cross-cutting audit. Domain services own their context, their workflow state, and their side effects. Both follow the same seven-stage lifecycle. Neither owns the other's data.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Shared request contract with tenant, user,    |
|             risk tier, and idempotency key; policy gate;  |
|             typed response states; common audit schema;   |
|             a small golden evaluation set per surface     |
| Defer this: Multi-provider optimization, semantic cache,  |
|             automated judge models, complex review flows  |
| Skip this:  A universal platform that owns every domain   |
|             workflow and side effect                       |
| Risk accepted: Some domain controls remain service-local  |
|             until shared contracts mature across teams     |
+------------------------------------------------------------+
```

The goal of the minimum viable version is not to build every control at once. It is to make the lifecycle explicit enough that the next AI feature the organization ships starts from the same production shape — with the same request fields, the same audit schema, and the same typed response states. That alignment is worth more in the first 90 days than any optimization built on top of inconsistent foundations.

## Reference Code

The implementation map above names the primary code path for each reference example. Start with `examples/ai-gateway/app/service.py` to see the gateway's seven-stage sequence in a single method. Then read `examples/enterprise-rag/app/service.py` and `examples/governance-moderation/app/service.py` side by side — the same lifecycle, two radically different execution paths, the same audit and response contracts.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-02`.

## Wrap Up

After this chapter, the system can:

- describe the seven-stage production AI lifecycle and place each control in the right order
- explain why a gateway, a RAG system, an agent workflow, a moderation system, and an evaluation harness all share one architecture pattern
- answer the CTO's question: which systems are affected by a policy change, and how do we verify the change took effect
- distinguish platform-owned controls from domain-owned state, and explain why conflating the two creates a platform that cannot serve its own users

It still cannot:

- explain in detail why each deterministic control must stay deterministic even when the model around it is probabilistic
- separate the gateway, the tool executor, and the policy engine into distinct implementation boundaries with clear ownership
- design any individual system — RAG, agent, moderation, evaluation — deeply enough for production in a regulated context

Those are the jobs of the next two chapters and the domain-specific parts of the book.

Design principle:

One lifecycle. One audit schema. One set of response states. Let domain services own what they understand.
