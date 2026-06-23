# Chapter 9: Bounded Autonomy

A university deploys a learning assistant that can tutor students, recommend practice, and adapt to progress. The first release helps students study. The second release lets the assistant choose learning paths. Then an academic-integrity review finds that the assistant sometimes gives direct answers to graded homework because it cannot distinguish practice from assessment.

The agent did not need more autonomy. It needed boundaries.

Bounded autonomy means the system can plan useful work, but it does not own policy, tool authorization, memory writes, or final authority over consequential actions. This chapter shows how to let agents help without letting them govern themselves.

## The Naive Approach

The naive design lets the agent plan and act from one prompt.

Let us look at the starting point.

Figure 9-1. The naive agent decides what to do and does it.

```text
User goal
   |
   v
Agent prompt
   |
   v
Plan and action
   |
   v
Result
```

As shown in Figure 9-1:

1. The user goal goes directly to the agent.
2. The agent chooses the plan.
3. The agent decides which tools or content to use.
4. The result is returned without separate policy gates.

This works for low-risk assistance. It fails when the agent can affect learning progress, customer accounts, or code repositories.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Agent-owned policy | Critical | The model decides whether a request is allowed | Cheating, unsafe guidance, or unauthorized actions can pass as help |
| Tool access without boundaries | Critical | The agent chooses actions from prompt text | Side effects can happen without deterministic authorization |
| Uncontrolled memory | High | The agent decides what to remember | Sensitive or incorrect data persists across sessions |
| No review gate | High | Consequential actions complete automatically | Humans see the decision only after harm occurs |
| Weak state model | Medium | Plans and progress are not checkpointed | Retries duplicate work or lose context |
| Poor evaluation | Medium | Success is measured by helpfulness alone | Safety and policy regressions stay hidden |

The naive agent is not foolish. It is a useful assistant for narrow, reversible work. The failure is letting the same shape operate where policy and side effects matter.

The first boundary is request policy.

## Step 1: Put Policy Before Planning

Let us put the request through a deterministic gate before the agent plans.

Figure 9-2. Policy runs before the planner.

```text
User goal
   |
   v
Request policy
   |
   +--> deny
   +--> review
   +--> allow
           |
           v
        Planner
```

As shown in Figure 9-2:

1. Policy checks consent, scope, risk tier, and unsupported requests.
2. Denied requests stop before planning.
3. Review-required requests route to a human path.
4. Only allowed requests reach the planner.

In a learning assistant, policy checks consent and academic-integrity mode. In a coding agent, policy checks repository scope and forbidden files. In a support chatbot, policy checks authentication and high-impact actions.

Now the agent can plan. The next question is whether the plan is allowed.

## Step 2: Validate the Plan Before Execution

Let us make the plan an inspectable object.

Figure 9-3. The planner proposes; deterministic policy approves.

```text
Planner
   |
   v
Plan
   |
   v
Plan policy
   |
   +--> deny
   +--> review
   +--> execute
```

As shown in Figure 9-3:

1. The planner produces a structured plan.
2. Plan policy checks tool names, target resources, risk, and review requirements.
3. Unsafe or out-of-scope plans are denied.
4. High-risk plans wait for review before execution.

This is the core of bounded autonomy. The agent may propose the next step. The system decides whether that step can happen.

## Step 3: Separate Memory and Progress State

Let us add state without giving the agent ownership of it.

Figure 9-4. Memory and progress writes pass through policy.

```text
Execution result
       |
       v
State update policy
       |
       +--> session state
       +--> durable memory
       +--> progress event
       +--> audit
```

As shown in Figure 9-4:

1. Session state records the current workflow.
2. Durable memory requires consent and write policy.
3. Progress events are idempotent.
4. Audit records the state transition.

The learning assistant updates mastery only after approved tutor responses. Conversational memory stores durable facts only after consent and sensitivity checks. Coding agents checkpoint patches and tests, not vague model thoughts.

## Production Runtime Flow

Let us walk through a bounded autonomous request.

1. The user submits a goal with tenant, user, risk tier, and idempotency key.
2. Request policy checks consent, scope, sensitive content, and unsupported modes.
3. The planner produces a structured plan with steps, tools, and expected outputs.
4. Plan policy checks tool allowlists, resource scope, and review requirements.
5. Approved steps execute through bounded tool or model adapters.
6. State checkpoints record progress after each approved step.
7. Human review receives high-risk or ambiguous cases before side effects complete.
8. Output validation checks the final result.
9. Audit records request, plan, policy decisions, tool calls, state updates, and terminal status.

Autonomy exists inside these boundaries. It does not replace them.

## Key Design Decision: Free Agent or Bounded Agent

Option A: free-form agent

Pros:
- Fast to prototype.
- Handles unexpected user goals.
- Requires fewer schemas at the start.

Cons:
- Policy is hard to enforce before action.
- Tool behavior is difficult to audit.
- Memory and state become uncontrolled.
- Review happens too late.

Option B: bounded agent

Pros:
- Plans are inspectable and enforceable.
- Tools run through typed contracts.
- State transitions are checkpointed.
- Review happens before consequential action.

Cons:
- Requires task schemas and plan policy.
- Some ambiguous goals route to review.
- The agent may feel less flexible in early demos.

Production systems should prefer bounded agents. Flexibility without authority control is not intelligence. It is risk.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Agent requests | 40 requests per second peak |
| Planned steps | 2 to 6 per request |
| Tool calls | 1 to 3 per successful request |
| Review route | 6 percent of high-risk requests |
| Checkpoint writes | one per completed step |
| Policy overhead | under 50 ms per gate |
| Audit events | request, plan, each tool call, terminal result |

The overhead is real. It is also what makes retry, review, and audit possible.

## The Decision We Almost Got Wrong

The tempting decision was to let the learning assistant decide whether a request was practice or homework.

It looked correct because the model understood the student's text. The failure appeared when graded homework questions looked like ordinary practice. The assistant answered directly.

The non-obvious problem was that academic-integrity policy depends on course state the model did not own.

We changed the design by checking mode, assignment context, and consent before planning. The tutor could teach, but policy decided what kind of help was allowed.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Request policy, structured plans, plan policy, |
|             tool allowlist, checkpoints, review state,     |
|             audit for plan and tool outcomes               |
| Defer this: Long-horizon planning and adaptive autonomy    |
|             based on past success                          |
| Skip this: Agent-owned policy for high-impact actions      |
| Risk accepted: Ambiguous requests route to review or       |
|             clarification                                  |
+------------------------------------------------------------+
```

The minimum viable version makes autonomy inspectable.

## Reference Code

Start with `examples/agent-workflow/app/service.py` for bounded planning, policy, tools, checkpoints, and review. Then read `examples/agent-workflow/labs/07-12-personalized-learning-assistant/app/service.py` for consent, assessment, content, progress, and audit.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-09`.

## Wrap Up

After this chapter, the system can:

- let agents plan without owning policy
- validate plans before tool execution
- checkpoint state and route risky work to review
- distinguish helpful autonomy from uncontrolled authority

It still cannot:

- design tool retries, durable checkpoints, and review queues in detail
- handle code-changing agents and multi-agent coordination deeply

Those are the jobs of the next three chapters.

Design principle:

An agent may propose work. Deterministic controls decide what work may happen.
