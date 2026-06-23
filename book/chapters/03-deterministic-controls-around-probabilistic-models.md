# Chapter 3: Deterministic Controls Around Probabilistic Models

A regional bank adds an AI fraud reviewer to its card authorization flow. The model is good at explaining suspicious transactions. It catches patterns the old rules missed. Then a production incident arrives: two identical retry events produce two different recommendations. One says step-up challenge. The other says approve. The payment system applies the second result because it arrived last.

The bank does not have a model quality problem. It has a control problem.

When a probabilistic model sits inside a production system, every surrounding decision must be deterministic. Policy, routing, budgets, schemas, side effects, and audit cannot drift because a model produced different text on a retry. This chapter shows where determinism belongs and why it cannot be delegated to the model.

## The Naive Approach

The naive design asks the model to do too much. The application sends the request, context, and policy text to the model. The model returns a recommendation and the application acts on it.

Let us look at the design before we separate the responsibilities.

Figure 3-1. The naive design: the model decides and explains.

```text
Request
   |
   v
Prompt with policy
   |
   v
LLM
   |
   v
Decision text
   |
   v
Application action
```

As shown in Figure 3-1:

1. Policy is embedded in prompt text.
2. The model interprets the policy and produces a decision.
3. The application parses the answer and takes action.
4. Retry behavior depends on whether the model produces the same output again.

This works in a demo because the examples are clean. It fails when the same input needs the same operational result every time.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Model-owned policy | Critical | The model interprets rules from prompt text | Regulated decisions cannot be defended or reproduced |
| Non-idempotent side effects | Critical | Retries can produce different recommendations | Duplicate requests can approve, hold, or decline differently |
| Untyped output | High | The model returns prose instead of a contract | Downstream systems parse brittle text and apply wrong actions |
| Non-deterministic routing | High | The model helps choose its own path | Cost, latency, and review requirements can drift per retry |
| Budget after execution | Medium | Cost is checked after provider work | Spend limits are discovered after money is already spent |
| Weak audit evidence | Medium | Logs capture text but not control decisions | Incidents require manual interpretation instead of replay |

The naive design is understandable. We already have a capable model. It is tempting to give it the policy and ask for the answer. The failure is giving probabilistic output authority over deterministic controls.

The first control to move out of the model is policy.

## Step 1: Move Policy Out of the Prompt

Let us look at what changes when policy becomes code and configuration, not prose in a prompt.

Figure 3-2. Policy runs before and after the model, outside the model.

```text
Request
   |
   v
Policy engine
   |
   v
Allowed evidence
   |
   v
Model
   |
   v
Policy-checked result
```

As shown in Figure 3-2:

1. Request policy runs before model execution.
2. The model receives only evidence and instructions the policy allows.
3. Output policy checks the result before it leaves the system.
4. The policy engine returns stable reason codes.

The model can summarize evidence. It can explain why a transaction looks risky. It can draft a response. It must not own the final policy decision.

In fraud detection, deterministic signals and policy thresholds decide approve, step-up, hold, or decline. In content moderation, classifier signals feed a channel policy that chooses allow, review, block, or escalate. In resume screening, protected-attribute redaction and explicit job criteria must run outside the scorer.

Policy is now reproducible. The next problem is whether the result has a shape the rest of the system can trust.

## Step 2: Require Structured Output and Validation

Let us trace what happens when a model result must satisfy a contract.

Figure 3-3. The model produces a candidate result. Validation decides whether it can be used.

```text
Model output
     |
     v
Schema validation
     |
     v
Safety and citation checks
     |
     v
Typed result or repair path
```

As shown in Figure 3-3:

1. The model output is treated as a candidate, not a fact.
2. Schema validation checks required fields and types.
3. Domain validation checks citations, scores, reason codes, and safety conditions.
4. Invalid output returns a typed failure, repair path, or review state.

This changes the contract. The system no longer asks, "Did the text look plausible?" It asks, "Did the output satisfy the schema and policy required for this route?"

A fraud reviewer must return a risk score, reason codes, model version, and summary. A RAG answer must include citations. A resume screening result must name job criteria and redaction status. If those fields are missing, the system should not guess.

The result is now typed. The next problem is how much work the system should spend producing it.

## Step 3: Make Routing and Budget Deterministic

Let us look at routing as a platform decision.

Figure 3-4. Routing and budget controls run before expensive work.

```text
Normalized request
        |
        v
Route profile
        |
        v
Budget reservation
        |
        v
Model, cache, review, or degraded path
```

As shown in Figure 3-4:

1. The route profile maps task type and risk tier to an allowed execution path.
2. Budget is estimated and reserved before provider access.
3. Fast, standard, grounded, regulated, and review paths have different limits.
4. Degraded output is allowed only when policy approves it.

Latency and cost are not model preferences. They are system constraints. A low-risk autocomplete can use a fast route. A regulated fraud decision cannot silently fall back to an unreviewed template. A high-risk request should route to review when the model is unavailable.

The graceful degradation blueprint makes this explicit: cache, template, review, or unavailable are policy-defined outcomes. They are not emergency improvisations.

## Production Runtime Flow

Let us walk through a deterministic request around a probabilistic model.

1. The request enters with tenant, user, task type, risk tier, request ID, and idempotency key.
2. The system checks whether the idempotency key already has a terminal result.
3. Policy validates authorization, data classification, allowed model tier, and review requirements.
4. Route policy selects the execution path, timeout, validation depth, fallback, and review behavior.
5. Budget and rate controls estimate cost and reserve capacity before model work.
6. Context systems load only permitted evidence.
7. The model produces a candidate output.
8. Schema, safety, citation, and domain validators check the output.
9. Deterministic policy maps the validated output to a terminal state.
10. Audit records the policy version, route, model version, reason codes, hashes, latency, and cost.
11. The response returns as completed, denied, degraded, waiting review, failed, or unavailable.

The model can vary. The control path cannot.

## Key Design Decision: Let the Model Decide or Let Policy Decide

Every AI system with business impact faces this decision.

Option A: model-owned decision

Pros:
- Fast to prototype.
- Handles ambiguous text without building many rules.
- Produces a natural-language explanation with the decision.

Cons:
- The same input can produce different outcomes on retries.
- Policy changes require prompt changes and behavior revalidation.
- Compliance teams cannot replay the decision reliably.
- Side effects depend on text interpretation.

Option B: policy-owned decision with model-supplied evidence

Pros:
- Policy outcomes are reproducible.
- Reason codes, thresholds, and review gates are versioned.
- The model can improve evidence quality without owning authority.
- Audit can reconstruct the decision path.

Cons:
- Requires schemas, validators, and policy configuration.
- Some edge cases need human review instead of model confidence.
- Product teams must design typed outcomes before launch.

For production systems, Option B is the safer default. The model may produce evidence. Policy decides what the system is allowed to do with it.

## Back-of-the-Envelope

Let us size a system where deterministic controls look small compared with model work.

| Item | Assumption |
| --- | --- |
| Online requests | 120 requests per second at peak |
| Model latency | 2.2 seconds p95 |
| Policy evaluation | 15 ms p95 |
| Schema validation | 8 ms p95 |
| Budget reservation | 10 ms p95 |
| Audit write | one terminal event per request |
| Retry rate | 2 percent of requests |
| Review route | 4 percent of high-risk requests |

At this scale, deterministic controls add under 40 ms p95 before the model call. That is less than 2 percent of model latency. But the controls prevent the most expensive failures: unauthorized data movement, duplicate side effects, unreplayable decisions, and unbounded spend.

The overhead is measurable. The risk reduction is structural.

## The Decision We Almost Got Wrong

The tempting decision was to let the model return the final fraud action.

It looked correct. The model had the transaction evidence and produced a risk score with a fluent explanation. The failure appeared during retries. One authorization event was replayed after a network timeout. The model returned a different recommendation, and the payment service applied the later result.

The non-obvious problem was that retry safety depends on deterministic terminal states. A model can help assess risk, but it cannot own idempotency, thresholds, or side effects.

We changed the design by making the model return structured evidence only. Policy owned the action. The idempotency store owned replay. Audit recorded both.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Policy engine, typed model output, schema      |
|             validation, idempotency store, audit reason    |
|             codes, and budget precheck                     |
| Defer this: Advanced model-judge calibration and complex   |
|             adaptive routing                               |
| Skip this: Prompt-only policy for regulated or high-risk   |
|            decisions                                       |
| Risk accepted: Some ambiguous cases route to review        |
|             instead of automatic completion                |
+------------------------------------------------------------+
```

The minimum viable version keeps authority outside the model. That is the line that matters.

## Reference Code

Start with `examples/ai-gateway/labs/07-16-latency-quality-router/app/service.py` and `examples/ai-gateway/labs/07-18-rate-limiting-cost-management/app/service.py`. They show deterministic route and budget decisions before provider work.

Then read `examples/governance-moderation/labs/07-10-llm-fraud-detection/app/service.py` and `examples/governance-moderation/labs/07-33-resume-screening/app/service.py`. They show models or scorers supplying evidence while policy owns terminal decisions.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-03`.

## Wrap Up

After this chapter, the system can:

- keep policy, routing, validation, budgets, and audit deterministic
- treat model output as candidate evidence instead of final authority
- make retries safe through idempotency and typed terminal states
- explain why high-risk workflows need review when deterministic controls cannot prove safety

It still cannot:

- separate model gateways, tool executors, and policy engines into distinct ownership boundaries
- design RAG, agentic workflows, and governance systems deeply enough for each domain

Those are the jobs of the next chapter and the domain sections that follow.

Design principle:

Let models produce evidence. Let deterministic services decide what the system is allowed to do.
