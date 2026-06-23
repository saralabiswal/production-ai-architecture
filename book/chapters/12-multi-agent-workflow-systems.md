# Chapter 12: Multi-Agent Workflow Systems

An operations team builds a multi-agent incident assistant. One agent analyzes metrics. One reads logs. One recommends runbooks. The demo catches a database saturation issue. In production, a metrics agent says the cache is failing while the logs agent says the database is failing. The coordinator posts both summaries to Slack. On-call engineers lose fifteen minutes reconciling the contradiction.

The problem is not multiple agents. The problem is no coordinator owning correctness.

Multi-agent systems are coordination systems. Agents do work. The orchestrator owns planning, dependencies, conflict detection, review, state, and audit.

## The Naive Approach

The naive design runs agents in parallel and combines their outputs.

Let us look at it.

Figure 12-1. The naive multi-agent system collects outputs without coordination.

```text
Goal
 |
 +--> Agent A
 +--> Agent B
 +--> Agent C
        |
        v
   Combined answer
```

As shown in Figure 12-1:

1. Several agents receive the same or related goal.
2. Each agent produces output independently.
3. The system combines results.
4. No shared task graph, dependency model, or conflict policy exists.

This works when agents produce independent summaries. It fails when results interact.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Conflicting outputs | Critical | No coordinator detects disagreement | Operators or users receive contradictory guidance |
| Missing policy ownership | Critical | Each agent interprets risk independently | Unsafe work can bypass review through a permissive agent |
| Dependency errors | High | Agents run before required evidence exists | Later steps consume incomplete or stale results |
| Duplicate side effects | High | Agents can call tools independently | Tickets, incidents, or notifications can duplicate |
| Weak audit | Medium | Only final text is recorded | The organization cannot reconstruct which agent did what |
| Role drift | Medium | Agents are not bound to responsibilities | Specialized agents become overlapping generalists |

The naive design is fine for brainstorming. Production needs orchestration.

## Step 1: Build an Explicit Task Graph

Let us add a coordinator.

Figure 12-2. The coordinator owns the plan.

```text
Workflow request
       |
       v
Coordinator
       |
       v
Task graph
       |
       +--> task A
       +--> task B depends on A
       +--> task C depends on A
```

As shown in Figure 12-2:

1. The coordinator receives the goal.
2. Request policy runs before planning.
3. The planner creates explicit tasks and dependencies.
4. Agents execute assigned tasks, not arbitrary work.

The task graph makes work schedulable and auditable.

## Step 2: Schedule Agents Through Dependencies

Let us run only tasks that are ready.

Figure 12-3. The scheduler controls execution order.

```text
Task graph
   |
   v
Scheduler
   |
   +--> ready task -> agent
   +--> blocked task waits
```

As shown in Figure 12-3:

1. The scheduler checks dependencies.
2. Ready tasks execute through role-specific agents.
3. Missing agents or dependency cycles block the workflow.
4. Results are stored before downstream tasks run.

Agents should not coordinate by chatting with each other. The workflow state should coordinate them.

## Step 3: Detect Conflicts and Route Review

Let us add the correctness boundary.

Figure 12-4. Conflict detection happens before terminal response.

```text
Agent results
      |
      v
Conflict detector
      |
      +--> completed
      +--> needs_review
      +--> blocked
```

As shown in Figure 12-4:

1. Agent outputs are validated.
2. Conflicts, missing evidence, or low confidence become reason codes.
3. Unresolved disagreement routes to human review.
4. Audit records task count, outputs, conflicts, and status.

The system should be allowed to stop. A coordinated `needs_review` is better than a confident but contradictory answer.

## Production Runtime Flow

Let us walk through a multi-agent workflow.

1. The client submits a workflow goal with tenant and idempotency key.
2. Request policy denies unsafe or unsupported goals.
3. The coordinator creates a task graph with roles and dependencies.
4. The scheduler runs dependency-ready tasks.
5. Role-specific agents produce typed task results.
6. Task results are validated and stored.
7. The scheduler continues until all tasks complete or a block appears.
8. Conflict detection compares agent outputs.
9. Conflicts route to review; consistent outputs complete.
10. Audit records plan, tasks, agents, results, conflicts, review state, and terminal status.

Multi-agent architecture is not "more agents." It is explicit coordination.

## Key Design Decision: Peer Agents or Coordinator-Owned Workflow

Option A: peer agents coordinate informally

Pros:
- Flexible.
- Easy to prototype.
- Good for exploratory work.

Cons:
- Hard to enforce dependencies.
- Conflicts become conversational noise.
- Tool side effects are difficult to coordinate.
- Audit is incomplete.

Option B: coordinator-owned workflow

Pros:
- Task graph and dependencies are explicit.
- Agents have bounded roles.
- Conflicts become typed outcomes.
- Review and audit are first-class.

Cons:
- Requires schemas and scheduler logic.
- Less flexible for open-ended brainstorming.
- The coordinator becomes a critical service.

For production workflows, Option B is the safer design. Agents should specialize. The coordinator should govern.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Workflow requests | 10 per second peak |
| Tasks per workflow | 3 to 12 |
| Agent roles | 4 to 8 |
| Conflict rate | 5 percent of completed workflows |
| Review route | 60 percent of conflicts |
| Audit events | one workflow event plus one event per task |
| Scheduler target | under 100 ms per scheduling cycle |

The agent calls may dominate latency. The scheduler dominates correctness.

## The Decision We Almost Got Wrong

The tempting decision was to let agents critique each other in a final debate step.

It looked useful. The model could compare summaries and choose a winner. The failure appeared when both agents had partial evidence and the debate chose the more fluent answer.

The non-obvious problem was that conflict resolution needs evidence and policy, not rhetoric.

We changed the design by detecting conflicts structurally and routing unresolved disagreements to review.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Coordinator, task graph schema, dependency     |
|             scheduler, role-specific agents, result        |
|             validation, conflict detection, review state   |
| Defer this: Dynamic agent creation and self-modifying      |
|             workflows                                      |
| Skip this: Peer agents with direct side effects and no     |
|             coordinator-owned state                        |
| Risk accepted: Some conflicts route to review              |
+------------------------------------------------------------+
```

The minimum viable version makes coordination explicit.

## Reference Code

Start with `examples/agent-workflow/labs/07-35-multi-agent-workflow-system/app/service.py`. Then compare `examples/agent-workflow/labs/07-27-multi-tenant-chatbot-platform/app/service.py` and `examples/agent-workflow/labs/07-30-cloud-anomaly-detection/app/service.py`.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-12`.

## Wrap Up

After this chapter, the system can:

- coordinate multiple agents through an explicit task graph
- schedule work by dependencies instead of conversation
- detect conflicting outputs before responding
- route unresolved disagreement to review with audit evidence

It still cannot:

- operate the platform under real load and cost pressure
- handle capacity, caching, failover, and regions

Those are the jobs of Part IV.

Design principle:

Agents do work. The coordinator owns correctness.
