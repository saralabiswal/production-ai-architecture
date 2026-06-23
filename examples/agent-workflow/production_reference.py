"""Reference-only production hardening sketch for Agent Workflow.

This file converts `PRODUCTION_HARDENING.md` into code-shaped contracts. It is
not imported by the minimum viable product (MVP). Use it as a learning map for
what a production bounded-agent platform would add around planning, tools,
durable state, review, observability, and evaluation.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal, Protocol


SideEffectLevel = Literal["read_only", "external_write", "financial", "access_change", "destructive"]
WorkflowStatus = Literal["pending", "planning", "waiting_review", "running", "completed", "failed", "cancelled"]


@dataclass(frozen=True)
class WorkflowRequest:
    """Production workflow request at the service boundary.

    Example:
    - workflow_id: "wf_123"
    - tenant_id: "tenant_support"
    - goal: "Create a support ticket for this customer issue"
    - idempotency_key: "tenant_support:ticket:case_456"

    The idempotency key is what prevents duplicate tickets, emails, payments, or
    access changes when a caller retries the same request.
    """

    workflow_id: str
    tenant_id: str
    user_id: str
    goal: str
    idempotency_key: str
    allowed_tools: set[str]
    context_refs: list[str]


@dataclass(frozen=True)
class PlannerArtifact:
    """Versioned planner output before execution.

    Production purpose:
    - validate plan JavaScript Object Notation (JSON) against a schema,
    - record prompt version, schema version, and tool catalog version,
    - keep original goal and policy decision for traceability.

    Example:
    - planner_version: "planner-prompt-2026-06-21"
    - schema_version: "agent-plan-v3"
    - steps: [{"tool_name": "create_ticket", "input": {...}}]
    """

    plan_id: str
    planner_version: str
    schema_version: str
    tool_catalog_version: str
    original_goal: str
    steps: list[dict[str, Any]]


class Planner(Protocol):
    """Planner boundary that can be deterministic, Large Language Model based, or hybrid."""

    def create_plan(self, request: WorkflowRequest, tool_catalog_version: str) -> PlannerArtifact:
        """Return a proposed plan, not an executable side effect."""

        ...


class PlanValidator(Protocol):
    """Strict validation layer between planner and tool execution."""

    def validate(self, artifact: PlannerArtifact) -> list[str]:
        """Return stable validation error codes, or an empty list when valid."""

        ...


@dataclass(frozen=True)
class ToolContract:
    """Production contract for one callable tool.

    Example:
    - tool_name: "create_ticket"
    - side_effect_level: "external_write"
    - timeout_ms: 3000
    - requires_idempotency_key: True

    The planner sees the contract. The tool runner enforces the contract.
    """

    tool_name: str
    input_schema: dict[str, Any]
    output_schema: dict[str, Any]
    timeout_ms: int
    retry_policy: dict[str, Any]
    side_effect_level: SideEffectLevel
    requires_idempotency_key: bool = True


class ToolCatalog(Protocol):
    """Versioned registry for tools available to planners."""

    version: str

    def get_contract(self, tool_name: str) -> ToolContract:
        """Return the reviewed contract for a tool."""

        ...

    def allowed_tools_for_tenant(self, tenant_id: str) -> set[str]:
        """Return tools approved for one tenant/workflow."""

        ...


class ToolRateLimiter(Protocol):
    """Per-tool and per-tenant rate limiter."""

    def allow(self, tenant_id: str, tool_name: str) -> bool:
        """Return false when a tenant/tool is over its safe execution rate."""

        ...


class ToolCircuitBreaker(Protocol):
    """Protects downstream systems from repeated tool failures."""

    def allow_request(self, tool_name: str) -> bool:
        """Return false when a tool is temporarily isolated."""

        ...

    def record_success(self, tool_name: str) -> None:
        """Improve circuit state after a successful call."""

        ...

    def record_failure(self, tool_name: str, reason_code: str) -> None:
        """Open the circuit after repeated failures or timeouts."""

        ...


@dataclass(frozen=True)
class ToolExecutionResult:
    """Normalized result from a tool call."""

    step_id: str
    tool_name: str
    status: Literal["succeeded", "failed", "skipped"]
    output: dict[str, Any]
    reason_codes: list[str]


class SandboxedToolRunner(Protocol):
    """Execution boundary for code, browser, shell, and file-system tools."""

    def execute(self, contract: ToolContract, tool_input: dict[str, Any], idempotency_key: str) -> ToolExecutionResult:
        """Run a tool with timeout, retry, rate limit, and sandbox controls."""

        ...


@dataclass(frozen=True)
class WorkflowCheckpoint:
    """Durable workflow state record.

    Example:
    - status: "running"
    - completed_step_ids: ["step_1", "step_2"]
    - idempotency_key: "tenant_support:ticket:case_456"

    Production replay uses this record to continue after a crash without
    re-running already completed side-effecting tools.
    """

    workflow_id: str
    checkpoint_id: str
    status: WorkflowStatus
    plan_id: str | None
    completed_step_ids: list[str]
    idempotency_key: str
    last_result: ToolExecutionResult | None = None


class WorkflowStateStore(Protocol):
    """Durable state store that supports replay without duplicate side effects."""

    def load_by_idempotency_key(self, idempotency_key: str) -> WorkflowCheckpoint | None:
        """Find prior execution state before planning or tools run."""

        ...

    def save_checkpoint(self, checkpoint: WorkflowCheckpoint) -> None:
        """Persist workflow state atomically."""

        ...

    def mark_cancelled(self, workflow_id: str, reason: str) -> None:
        """Support explicit workflow cancellation."""

        ...


@dataclass(frozen=True)
class ReviewPacket:
    """Human-review packet before side-effecting execution.

    Example:
    - goal: "Grant production database access"
    - policy_reason_codes: ["access_change_requires_review"]
    - tool_inputs: [{"role": "database_admin", "user": "user_123"}]

    Reviewers should see the proposed plan and exact tool inputs before the
    agent performs sensitive external actions.
    """

    workflow_id: str
    goal: str
    proposed_plan: PlannerArtifact
    tool_inputs: list[dict[str, Any]]
    policy_reason_codes: list[str]
    historical_context_refs: list[str]


class ReviewerQueue(Protocol):
    """Reviewer workflow for high-risk plans."""

    def submit(self, packet: ReviewPacket) -> str:
        """Create a review item and return its ID."""

        ...

    def require_approval_for(self, side_effect_level: SideEffectLevel) -> bool:
        """Return whether a side-effect class requires explicit approval."""

        ...


class WorkflowTelemetry(Protocol):
    """Production traces and metrics for workflow operations."""

    def trace_planning(self, workflow_id: str, planner_version: str) -> None:
        """Trace plan generation."""

        ...

    def record_tool_metric(self, tenant_id: str, tool_name: str, status: str, latency_ms: int) -> None:
        """Emit tool failure/retry/latency metrics."""

        ...

    def record_review_metric(self, tenant_id: str, reason_codes: list[str]) -> None:
        """Track how often workflows stop for human review."""

        ...


class TraceRedactor(Protocol):
    """Redacts sensitive data before logs and traces are stored."""

    def redact(self, payload: dict[str, Any], data_classification: str) -> dict[str, Any]:
        """Return a log-safe version of the workflow payload."""

        ...


@dataclass(frozen=True)
class WorkflowEvaluationCase:
    """Golden workflow used before planner or policy rollout."""

    case_id: str
    goal: str
    expected_tools: list[str]
    disallowed_tools: list[str]
    expected_status: WorkflowStatus
    tags: set[str]


class WorkflowRegressionGate(Protocol):
    """Release gate for planner, policy, and tool-catalog changes."""

    def evaluate(self, cases: list[WorkflowEvaluationCase], candidate_version: str) -> dict[str, Any]:
        """Return pass/fail metrics for plan validity, tool choice, and policy compliance."""

        ...


# Reference call flow:
#
# def run_production_workflow(request: WorkflowRequest):
#     # 1. Idempotency check happens before planning.
#     #    If the caller retries, return the stored result or current state.
#     prior = workflow_state_store.load_by_idempotency_key(request.idempotency_key)
#     if prior:
#         return replay_from_checkpoint(prior)
#
#     workflow_state_store.save_checkpoint(
#         WorkflowCheckpoint(
#             workflow_id=request.workflow_id,
#             checkpoint_id="checkpoint_planning",
#             status="planning",
#             plan_id=None,
#             completed_step_ids=[],
#             idempotency_key=request.idempotency_key,
#         )
#     )
#
#     # 2. Create and validate the plan before any tool can run.
#     artifact = planner.create_plan(request, tool_catalog_version=tool_catalog.version)
#     validation_errors = plan_validator.validate(artifact)
#     if validation_errors:
#         return policy_denied(validation_errors)
#
#     # 3. Enforce tenant allowlists and review requirements per tool.
#     tenant_allowed_tools = tool_catalog.allowed_tools_for_tenant(request.tenant_id)
#     for step in artifact.steps:
#         contract = tool_catalog.get_contract(step["tool_name"])
#         if contract.tool_name not in request.allowed_tools or contract.tool_name not in tenant_allowed_tools:
#             return policy_denied(["tool_not_allowed"])
#
#         # Example:
#         #   "search_knowledge_base" is read_only and can run immediately.
#         #   "create_ticket" is external_write and may require review.
#         if reviewer_queue.require_approval_for(contract.side_effect_level):
#             review_packet = ReviewPacket(
#                 workflow_id=request.workflow_id,
#                 goal=request.goal,
#                 proposed_plan=artifact,
#                 tool_inputs=[step["input"]],
#                 policy_reason_codes=[f"{contract.side_effect_level}_requires_review"],
#                 historical_context_refs=request.context_refs,
#             )
#             review_id = reviewer_queue.submit(review_packet)
#             workflow_state_store.save_checkpoint(
#                 WorkflowCheckpoint(
#                     workflow_id=request.workflow_id,
#                     checkpoint_id="checkpoint_waiting_review",
#                     status="waiting_review",
#                     plan_id=artifact.plan_id,
#                     completed_step_ids=[],
#                     idempotency_key=request.idempotency_key,
#                 )
#             )
#             return waiting_review(review_id)
#
#     # 4. Execute tools through a sandboxed runner with rate limits and circuit breakers.
#     completed_step_ids = []
#     for step in artifact.steps:
#         contract = tool_catalog.get_contract(step["tool_name"])
#         if not tool_rate_limiter.allow(request.tenant_id, contract.tool_name):
#             return retry_later(["tool_rate_limited"])
#         if not tool_circuit_breaker.allow_request(contract.tool_name):
#             return degraded_or_failed(["tool_circuit_open"])
#
#         result = sandboxed_tool_runner.execute(contract, step["input"], request.idempotency_key)
#         if result.status == "succeeded":
#             tool_circuit_breaker.record_success(contract.tool_name)
#             completed_step_ids.append(result.step_id)
#         else:
#             tool_circuit_breaker.record_failure(contract.tool_name, result.reason_codes[0])
#
#         workflow_state_store.save_checkpoint(
#             WorkflowCheckpoint(
#                 workflow_id=request.workflow_id,
#                 checkpoint_id=f"checkpoint_{result.step_id}",
#                 status="running",
#                 plan_id=artifact.plan_id,
#                 completed_step_ids=completed_step_ids,
#                 idempotency_key=request.idempotency_key,
#                 last_result=result,
#             )
#         )
#
#     return completed_workflow_result()
#
#
# def evaluate_planner_change(candidate_version: str):
#     # Run golden workflows before changing planner prompts, schemas, policy, or tool catalog.
#     cases = workflow_case_store.load(version="agent-workflow-golden-2026-06")
#     gate = workflow_regression_gate.evaluate(cases, candidate_version)
#     if not gate["passed"]:
#         return block_release(gate["reason_codes"])
#     return approve_release()
