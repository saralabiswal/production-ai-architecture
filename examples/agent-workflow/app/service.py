"""Main orchestration for the Agent Workflow learning example.

Learning comment format:
- Sequence XX: maps code to `docs/diagrams/agent-workflow/code-calling-sequence.md`.
- Gate N: marks a workflow control point before tool execution.
- Purpose: explains why the method exists in the architecture.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace
from uuid import uuid4

from .checkpoint import CheckpointStore, checkpoint
from .policy import evaluate_plan, evaluate_request
from .schemas import Checkpoint, PlanStep, PolicyDecision, ToolResult, WorkflowRequest, WorkflowResult
from .tools import ToolExecutor


class Planner:
    """Creates a bounded plan from a user goal.

    This planner is intentionally deterministic. The architecture lesson is
    that planning should produce an inspectable list of tool steps before any
    side-effecting tool is executed.
    """

    def plan(self, request: WorkflowRequest) -> list[PlanStep]:
        """Sequence 07d-08d: produce a bounded, inspectable tool plan.

        Purpose: planning is separated from execution so policy and review can
        inspect proposed tool calls before side effects happen.
        """

        # Every allowed workflow starts with retrieval and drafting.
        #
        # Example goal:
        #   "summarize the customer issue"
        #
        # Generated plan:
        #   step_01 -> search_knowledge
        #   step_02 -> draft_response
        #
        # These are deterministic local tools in this minimum viable product,
        # but the plan shape mirrors production agent plans that may call
        # external systems.
        steps = [
            PlanStep(
                step_id="step_01",
                tool_name="search_knowledge",
                purpose="Find policy or operational guidance related to the goal.",
                input={"goal": request.goal, "tenant_id": request.tenant_id},
            ),
            PlanStep(
                step_id="step_02",
                tool_name="draft_response",
                purpose="Prepare a response or action summary from retrieved guidance.",
                input={"goal": request.goal, "user_id": request.user_id},
            ),
        ]

        # Goals that imply follow-up ownership add a ticket step.
        #
        # Example:
        #   "escalate this bug"
        #   -> adds step_03 create_ticket
        #
        # This makes side-effecting tools visible in tests and plan policy.
        if any(term in request.goal.lower() for term in {"ticket", "escalate", "bug"}):
            steps.append(
                PlanStep(
                    step_id="step_03",
                    tool_name="create_ticket",
                    purpose="Create a follow-up ticket for operational ownership.",
                    input={"goal": request.goal, "tenant_id": request.tenant_id},
                )
            )

        return steps


class AgentWorkflowService:
    """Runs one bounded agent workflow with policy, checkpoints, and tools."""

    def __init__(
        self,
        planner: Planner | None = None,
        tools: ToolExecutor | None = None,
        checkpoint_store: CheckpointStore | None = None,
        allowed_tools: set[str] | None = None,
    ) -> None:
        """Wire planner, tool registry, checkpoint store, and tool allowlist."""

        # Dependencies are injectable so tests can replace the planner, tool
        # executor, checkpoint store, or allowlist.
        self.planner = planner or Planner()
        self.tools = tools or ToolExecutor()
        self.checkpoints = checkpoint_store or CheckpointStore()
        self.allowed_tools = allowed_tools or self.tools.names

    def run(self, request: WorkflowRequest) -> WorkflowResult:
        """Sequence 02-15f: execute the workflow control path.

        Purpose: enforce idempotency, request policy, plan policy, optional
        human review, tool execution, checkpointing, and stable result shaping.
        """

        # Sequence 03-05a / Gate 0: replay duplicate idempotency keys before any
        # planning or tool execution can repeat side effects.
        #
        # Example:
        #   idempotency_key = "idem_123"
        #   first call executes tools and stores result
        #   second call returns stored result with replayed=True
        replayed = self.checkpoints.get_result(request.idempotency_key)
        if replayed:
            return replayed

        # Trace/run IDs make one workflow execution easy to correlate across
        # result, checkpoints, and logs in a production system.
        #
        # trace_id groups events across systems.
        # run_id identifies this specific workflow execution.
        trace_id = f"trace_{uuid4().hex[:12]}"
        run_id = f"run_{uuid4().hex[:12]}"
        checkpoints = [checkpoint(1, "started", "workflow accepted by service")]
        tool_results: list[ToolResult] = []

        # Sequence 05b-06b / Gate 1: stop blocked or high-risk requests before
        # a plan can be generated.
        #
        # Example:
        #   blocked goal -> policy_denied and plan=[]
        #   review goal -> continue to planning, then wait before tools
        request_decision = evaluate_request(request)
        if not request_decision.allowed:
            result = self._result(
                request=request,
                run_id=run_id,
                status="policy_denied",
                output={},
                decision=request_decision,
                plan=[],
                tool_results=tool_results,
                checkpoints=[*checkpoints, checkpoint(2, "stopped", "request policy denied workflow")],
                trace_id=trace_id,
            )
            self.checkpoints.save_result(request.idempotency_key, result)
            return result

        # Sequence 07d-08d: build the proposed tool plan after request policy.
        #
        # Planning is not execution. A plan is just inspectable intent:
        #   "I want to call search_knowledge with this input"
        #   "I want to call draft_response with this input"
        plan = self.planner.plan(request)
        checkpoints.append(checkpoint(2, "planned", f"{len(plan)} tool steps generated"))

        # Sequence 09d-10d / Gate 2: enforce allowed tools before execution.
        #
        # Example:
        #   allowed_tools = {"search_knowledge"}
        #   plan includes "draft_response"
        #   result -> policy_denied before any tool call
        plan_decision = evaluate_plan(plan, self.allowed_tools)
        if not plan_decision.allowed:
            result = self._result(
                request=request,
                run_id=run_id,
                status="policy_denied",
                output={},
                decision=plan_decision,
                plan=plan,
                tool_results=tool_results,
                checkpoints=[*checkpoints, checkpoint(3, "stopped", "plan requested a disallowed tool")],
                trace_id=trace_id,
            )
            self.checkpoints.save_result(request.idempotency_key, result)
            return result

        # Sequence 11e-13e / Gate 3: human-review requests return the plan but
        # do not execute tools.
        #
        # This is important: the reviewer can inspect the proposed plan and tool
        # inputs before side effects happen.
        if request_decision.review_required:
            result = self._result(
                request=request,
                run_id=run_id,
                status="waiting_review",
                output={"message": "workflow requires human approval before tool execution"},
                decision=request_decision,
                plan=plan,
                tool_results=tool_results,
                checkpoints=[*checkpoints, checkpoint(3, "waiting_review", "human approval required")],
                trace_id=trace_id,
            )
            self.checkpoints.save_result(request.idempotency_key, result)
            return result

        # Sequence 11f-12f: execute each approved step through the tool registry.
        #
        # At this point, request policy passed, plan policy passed, and no human
        # review is required.
        for index, step in enumerate(plan, start=3):
            tool_results.append(self.tools.execute(step))
            checkpoints.append(checkpoint(index, "tool_completed", f"{step.tool_name} completed"))

        # Sequence 13f-15f: shape the completed result and save it for replay.
        #
        # `last_tool_output` makes the terminal response easy to inspect without
        # hiding the full per-tool results.
        output = {
            "summary": "workflow completed",
            "last_tool_output": tool_results[-1].output if tool_results else {},
        }
        result = self._result(
            request=request,
            run_id=run_id,
            status="completed",
            output=output,
            decision=request_decision,
            plan=plan,
            tool_results=tool_results,
            checkpoints=[*checkpoints, checkpoint(len(checkpoints) + 1, "completed", "workflow completed")],
            trace_id=trace_id,
        )
        self.checkpoints.save_result(request.idempotency_key, result)
        return result

    def _result(
        self,
        request: WorkflowRequest,
        run_id: str,
        status: str,
        output: dict,
        decision: PolicyDecision,
        plan: list[PlanStep],
        tool_results: list[ToolResult],
        checkpoints: list[Checkpoint],
        trace_id: str,
    ) -> WorkflowResult:
        """Sequence 07c/11e/13f: build the stable workflow result object."""

        # `replace(decision)` copies the immutable decision object into the
        # result. Every terminal path returns this same shape, so callers can
        # inspect status, policy, plan, tool results, checkpoints, and trace ID
        # consistently.
        return WorkflowResult(
            request_id=request.request_id,
            run_id=run_id,
            status=status,
            output=output,
            policy_decision=replace(decision),
            plan=plan,
            tool_results=tool_results,
            checkpoints=checkpoints,
            trace_id=trace_id,
        )
