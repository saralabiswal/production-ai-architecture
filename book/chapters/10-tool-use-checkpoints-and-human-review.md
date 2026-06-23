# Chapter 10: Tool Use, Checkpoints, and Human Review

A customer support agent is allowed to look up orders, draft refunds, and create tickets. The demo is smooth. Then a retry after a timeout creates two refund tickets for the same customer. One ticket is approved by a human. The other is still open. Finance finds the duplicate three days later.

The tool did not fail. The workflow did.

Tool use turns text generation into side effects. Once a system can create tickets, schedule meetings, update memory, route notifications, or hand off to humans, it needs checkpoints, idempotency, and review before action.

## The Naive Approach

The naive design lets the model call tools directly.

Let us look at that path.

Figure 10-1. The naive tool path trusts the generated action.

```text
User request
    |
    v
Agent
    |
    v
Tool call
    |
    v
Side effect
```

As shown in Figure 10-1:

1. The agent chooses a tool.
2. The tool is called with model-generated input.
3. The side effect happens immediately.
4. Retries and review are afterthoughts.

This is acceptable for read-only tools. It fails for actions that change state.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Duplicate side effects | Critical | Tool calls are not idempotent | Retries create duplicate tickets, notifications, or memory writes |
| Unauthorized action | Critical | Tool execution does not check policy separately | The agent can act outside the user's authority |
| Missing review gate | High | High-risk actions execute immediately | Humans approve or reject after the action already happened |
| Lost workflow state | High | There is no checkpoint before and after tools | Recovery cannot distinguish pending, completed, and failed steps |
| Weak tool audit | Medium | Logs record result text but not tool input/output | Incidents cannot reconstruct what changed |
| No handoff contract | Medium | Review is a message, not a workflow state | Human agents lack evidence packets and reason codes |

The naive tool path is useful for prototypes. Production requires a tool execution boundary.

## Step 1: Add Typed Tool Contracts

Let us put every tool behind a contract.

Figure 10-2. Tools receive typed requests, not free-form model intent.

```text
Proposed action
       |
       v
Tool contract
       |
       +--> tool name
       +--> typed input
       +--> permissions
       +--> idempotency key
       v
Tool executor
```

As shown in Figure 10-2:

1. The agent proposes an action.
2. The system converts it into a typed tool request.
3. Tool policy checks authority and risk.
4. The executor owns side effects and idempotency.

Email assistants, support bots, voice assistants, memory systems, and notification systems use different tools. The boundary is the same.

## Step 2: Add Checkpoints Around Side Effects

Let us trace state before and after a tool call.

Figure 10-3. Checkpoints make retries safe.

```text
Plan step
   |
   v
Checkpoint: pending
   |
   v
Tool executor
   |
   v
Checkpoint: completed or failed
```

As shown in Figure 10-3:

1. The workflow records a pending step before execution.
2. The executor uses an idempotency key for the side effect.
3. Completion or failure is written as a checkpoint.
4. Retries replay the checkpoint instead of repeating unsafe work.

This is how support bots avoid duplicate refunds, email assistants avoid duplicate calendar holds, and memory systems avoid duplicate durable memories.

## Step 3: Route Human Review Before Consequential Action

Let us make review a terminal or blocking state.

Figure 10-4. Review receives an evidence packet before action completes.

```text
Proposed action
       |
       v
Review policy
       |
       +--> execute
       +--> waiting_review
                |
                v
          Evidence packet
```

As shown in Figure 10-4:

1. Review policy evaluates action risk.
2. Low-risk actions can execute automatically.
3. High-risk actions create an evidence packet.
4. Human approval resumes the workflow through the same executor.

Review is not an email to a queue. It is a state with evidence, reason codes, and audit.

## Production Runtime Flow

Let us walk through safe tool execution.

1. The request enters with tenant, user, task, and idempotency key.
2. Request policy checks whether the workflow may start.
3. The planner proposes a structured action.
4. Tool policy checks tool name, input, resource scope, and review requirements.
5. The workflow writes a pending checkpoint.
6. If review is required, an evidence packet is created and the response returns `waiting_review`.
7. If execution is allowed, the tool executor runs with an idempotency key.
8. The workflow records completed or failed state.
9. Audit records request, tool input hash, tool output, reason codes, reviewer outcome, and trace ID.

Tools are where agent systems become operational systems.

## Key Design Decision: Tool Calls as Model Output or Workflow Steps

Option A: model-emitted tool calls

Pros:
- Fast and flexible.
- Good for read-only exploration.
- Reduces orchestration code.

Cons:
- Hard to enforce authorization before side effects.
- Retry safety is weak.
- Review lacks structured evidence.
- Tool schemas drift with prompts.

Option B: workflow-owned tool steps

Pros:
- Tools are typed and policy-checked.
- Idempotency and checkpoints are explicit.
- Review gets evidence before action.
- Audit records every side effect.

Cons:
- Requires tool registry and state store.
- Some dynamic behavior must be modeled as plans.
- More engineering work before first launch.

For production, tool calls should be workflow steps. The model can propose them. The executor owns them.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Workflow requests | 25 requests per second peak |
| Tool calls per request | 1 to 4 |
| Retry rate | 3 percent |
| Review route | 8 percent of side-effecting actions |
| Checkpoint writes | 2 per tool call |
| Duplicate-prevention target | zero duplicate side effects for same idempotency key |
| Review queue target | under 10 minutes median for urgent cases |

The state store becomes part of reliability. If it is weak, the tool system is unsafe.

## The Decision We Almost Got Wrong

The tempting decision was to treat tool failures as chat failures.

It looked correct. If the refund tool timed out, the assistant could apologize and try again. The failure appeared when the first tool call actually succeeded but the response timed out. The retry created a second ticket.

The non-obvious problem was that side-effect status and response delivery are different facts.

We changed the design by writing a pending checkpoint before execution and using the same idempotency key inside the tool executor.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Tool registry, typed tool requests, tool       |
|             policy, idempotency keys, checkpoints, review  |
|             evidence packets, tool audit                   |
| Defer this: Complex long-running orchestration and         |
|             automated reviewer assignment                  |
| Skip this: Direct model-to-tool side effects for anything  |
|             irreversible                                   |
| Risk accepted: Some actions wait for manual review         |
+------------------------------------------------------------+
```

The minimum viable version makes side effects safe before making agents more capable.

## Reference Code

Start with `examples/agent-workflow/app/service.py`, `examples/agent-workflow/app/tools.py`, and `examples/agent-workflow/app/checkpoint.py`. Then read the customer support, email assistant, conversational memory, notification, and voice assistant lab services for domain-specific tool boundaries.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-10`.

## Wrap Up

After this chapter, the system can:

- execute tools through typed, policy-checked contracts
- prevent duplicate side effects with idempotency and checkpoints
- route risky actions to human review before completion
- audit every side-effecting step

It still cannot:

- handle repository-changing agents and code migration safely
- coordinate multiple agents across task graphs

Those are the jobs of the next two chapters.

Design principle:

Every side effect is a workflow step, not a model response.
