# Chapter 4: Model Gateways, Tool Executors, and Policy Engines

A software company builds an internal AI platform after three teams ship separate assistants. The platform team centralizes everything into one service. It calls models, runs policy, executes tools, stores workflow state, opens pull requests, creates support tickets, and routes human review. For two months, adoption looks strong.

Then the first serious incident arrives. A support workflow and a coding workflow both need a policy change. The support team wants stricter refund review. The engineering team needs a new repository command allowlist. Both changes touch the same central service. The release is delayed for nine days because no one can tell whether the policy change might break tool execution for another domain.

The platform did not fail because it was centralized. It failed because it collapsed three different boundaries into one.

This chapter separates the model gateway, the tool executor, and the policy engine. They work together. They should not have the same ownership or failure mode.

## The Naive Approach

The naive design creates one AI service that owns every control.

Let us look at the combined service before we split it.

Figure 4-1. One service owns model access, tools, policy, state, and review.

```text
Application
    |
    v
All-purpose AI service
    |
    +--> Model provider
    +--> Tools
    +--> Policy rules
    +--> Workflow state
    +--> Audit
```

As shown in Figure 4-1:

1. Applications call one shared service.
2. The service decides policy, calls models, executes tools, and stores state.
3. Tool permissions and model routing share the same release path.
4. Domain-specific workflows accumulate inside the platform boundary.

This design is attractive because it gives product teams one integration point. It is also the fastest way for a platform team to become the owner of every domain-specific exception.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Policy and side effects share one blast radius | Critical | The same service owns rules and irreversible actions | A policy bug can trigger wrong tool execution across domains |
| Domain state leaks into platform state | High | The gateway stores workflow-specific records | Platform releases become tied to product workflow migrations |
| Tool authorization is too generic | High | One service tries to express all tool rules | Dangerous actions get overbroad allowlists or excessive denials |
| Model routing is coupled to tools | Medium | Provider changes deploy with workflow changes | Model migrations become slower and riskier than needed |
| Audit meaning is inconsistent | Medium | One event schema tries to describe every action | Incident reconstruction loses domain-specific evidence |

The combined service is not a mistake at prototype size. It becomes a mistake when model access, tool side effects, and policy decisions evolve at different speeds.

The first boundary to separate is model access.

## Step 1: Put Model Access Behind a Gateway

Let us look at the model gateway by itself.

Figure 4-2. The gateway owns provider access and platform controls.

```text
Application or workflow
        |
        v
   AI Gateway
        |
        +--> Auth and tenant
        +--> Route and budget
        +--> Provider adapter
        +--> Model audit
```

As shown in Figure 4-2:

1. The gateway owns provider credentials and adapters.
2. It enforces tenant, model allowlist, route, budget, cache, and fallback policy.
3. It returns a typed model result with usage, cost, route, and trace metadata.
4. It does not own business workflow state.

The gateway is the right place for cross-cutting model controls. It is the wrong place for refund state, pull request state, medical triage state, or legal matter review state.

The gateway controls model access. The next boundary controls side effects.

## Step 2: Put Tools Behind Executors

Let us look at a tool executor as a separate boundary.

Figure 4-3. Tools execute through typed contracts and side-effect controls.

```text
Workflow service
       |
       v
Tool executor
       |
       +--> Tool policy
       +--> Idempotency
       +--> Side-effect adapter
       +--> Tool audit
```

As shown in Figure 4-3:

1. The workflow service requests a tool action through a typed contract.
2. The executor checks tool-specific authorization.
3. Idempotency prevents duplicate tickets, refunds, commits, or notifications.
4. The executor records the side effect and returns a typed result.

A coding agent does not need the same tool executor as a support chatbot. One touches repository files and test runners. The other looks up orders, creates tickets, or starts refund workflows. A voice assistant adds speech turns and confirmation boundaries.

The common idea is not one tool service. The common idea is one rule: tools are side-effect boundaries. They need contracts, policy, idempotency, and audit.

The gateway and executor can now do work. The next question is who decides whether the work is allowed.

## Step 3: Keep Policy as a Separate Decision Boundary

Let us separate policy from execution.

Figure 4-4. The policy engine decides; gateways and executors enforce.

```text
Request context
      |
      v
Policy engine
      |
      +--> allow
      +--> deny
      +--> review
      +--> degrade
      |
      v
Gateway or tool executor
```

As shown in Figure 4-4:

1. The policy engine receives context: tenant, user, task, data class, risk tier, tool, and route.
2. It returns a decision with stable reason codes.
3. Gateways enforce model policy.
4. Tool executors enforce side-effect policy.
5. Domain services provide the context the policy engine needs.

Policy is not just authorization. It includes data classification, model tier, review requirements, allowed tools, output destinations, fallback rules, and retention requirements.

Keeping policy separate lets governance teams version rules without owning every execution adapter. It also lets product teams evolve domain workflows without rewriting platform controls.

The boundaries are now separate. We need to see how they work together.

## Production Runtime Flow

Let us walk through a workflow that uses all three boundaries.

1. The application sends a typed request to a domain workflow service.
2. The workflow service normalizes identity, tenant, task, risk tier, and idempotency key.
3. The policy engine checks whether the workflow may proceed.
4. The workflow service asks the AI gateway for a model result when model reasoning is needed.
5. The gateway applies route, budget, provider, fallback, and model audit controls.
6. The workflow service validates the model result and decides whether a tool action is proposed.
7. The policy engine checks the proposed tool action against tenant, user, risk, and domain rules.
8. The tool executor applies idempotency and executes the allowed side effect.
9. The workflow service records terminal state and review status.
10. Audit events from policy, gateway, tool executor, and workflow state share a trace ID.
11. The caller receives a typed response.

The important point is ownership. The gateway owns model access. The executor owns side effects. The policy engine owns decisions. The workflow service owns domain state.

## Key Design Decision: Centralize the Service or Centralize the Contracts

Organizations often confuse shared architecture with one shared service.

Option A: one central service owns all boundaries

Pros:
- One team can ship a complete platform quickly.
- Product teams have one integration point.
- Logs and traces start in one place.

Cons:
- Domain state accumulates inside the platform.
- Every new tool becomes a platform release.
- Policy changes and side-effect changes share a blast radius.
- The service becomes too generic for real domain needs and too large for safe operation.

Option B: separate gateway, executor, and policy boundaries with shared contracts

Pros:
- Each boundary has a clear owner and failure mode.
- Model changes do not require tool-executor releases.
- Tool side effects can use domain-specific controls.
- Policy can be versioned and reviewed independently.

Cons:
- Trace IDs and audit schemas must be consistent across services.
- Teams need discipline around request and response contracts.
- More services require clearer operational ownership.

For production organizations, Option B ages better. Centralize the contracts. Do not centralize every responsibility into one service.

## Back-of-the-Envelope

Let us size the operational difference.

| Item | Assumption |
| --- | --- |
| Product workflows | 8 across support, engineering, voice, and operations |
| Model routes | 5 shared route profiles |
| Tool families | 12 domain-specific tool groups |
| Policy changes | 3 to 5 per month in a regulated environment |
| Tool side-effect volume | 20 requests per second peak |
| Gateway model volume | 120 requests per second peak |
| Audit requirement | one trace spanning policy, model, tool, and workflow events |
| Release target | policy changes deploy independently of tool adapters |

If one service owns everything, every policy change risks every tool family. If the boundaries are separate, a refund policy change touches support policy and support executor tests. It does not touch code migration.

The architecture reduces coordination cost by making ownership visible.

## The Decision We Almost Got Wrong

The tempting decision was to put tool execution inside the model gateway.

It looked correct. The gateway already had identity, policy, audit, and provider adapters. Adding tool adapters felt like the next feature.

The failure appeared when a coding agent needed repository-scoped file permissions and a support bot needed refund review rules. Both were "tools," but the risk models were unrelated. One needed branch protection and tests. The other needed customer authentication and payment policy.

The non-obvious problem was that tools are domain side effects, not model-provider extensions.

We changed the design by keeping the gateway focused on model access. Tool executors moved into domain workflow boundaries, with shared policy and audit contracts.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: AI gateway for model access, one domain tool   |
|             executor, shared policy decision contract,     |
|             shared trace and audit IDs                     |
| Defer this: Organization-wide tool marketplace and complex |
|             policy authoring UI                            |
| Skip this: One platform service that owns every workflow   |
|             state and every side effect                    |
| Risk accepted: Some domain-specific tool rules stay local  |
|             while common policy schemas mature             |
+------------------------------------------------------------+
```

The minimum viable version proves the separation. It does not need to generalize every tool.

## Reference Code

Start with `examples/ai-gateway/app/service.py` for the model gateway boundary. Then read `examples/agent-workflow/app/service.py` and `examples/agent-workflow/app/tools.py` for tool execution and checkpoints.

For concrete domain tools, compare `examples/agent-workflow/labs/07-01-ai-coding-agent/app/service.py`, `examples/agent-workflow/labs/07-02-customer-support-chatbot/app/service.py`, and `examples/agent-workflow/labs/07-34-voice-assistant/app/service.py`.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-04`.

## Wrap Up

After this chapter, the system can:

- separate model access, tool side effects, and policy decisions into distinct boundaries
- explain why tool executors need domain-specific contracts and idempotency
- keep policy versioning independent from provider and tool adapter releases
- design traces that connect gateway, policy, tool, and workflow events

It still cannot:

- design the full enterprise retrieval system that supplies authorized evidence
- handle source freshness, citations, and conflicting facts in detail

Those are the jobs of the RAG chapters that follow.

Design principle:

Centralize platform contracts. Do not centralize every domain responsibility.
