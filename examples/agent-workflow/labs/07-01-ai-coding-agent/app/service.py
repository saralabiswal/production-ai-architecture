"""Main orchestration for the AI Coding Agent lab.

Learning comment format:
- Sequence XX: maps code to `docs/diagrams/ai-coding-agent/code-calling-sequence.md`.
- Gate N: marks an explicit control point before file changes are committed.
- Purpose: explains why the method exists in the architecture.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from uuid import uuid4

from .checkpoint import CheckpointStore, checkpoint
from .planner import CodingPlanner
from .policy import evaluate_plan, evaluate_request, merge_decisions
from .schemas import ChangePlan, Checkpoint, CodingRequest, CodingResult, PolicyDecision, TestResult
from .testing import DeterministicTestRunner
from .workspace import InMemoryWorkspace


class CodingAgentService:
    """Run one bounded coding-agent workflow."""

    def __init__(
        self,
        workspace: InMemoryWorkspace | None = None,
        planner: CodingPlanner | None = None,
        test_runner: DeterministicTestRunner | None = None,
        checkpoint_store: CheckpointStore | None = None,
    ) -> None:
        """Wire the workspace, planner, test runner, and idempotency store."""

        # Dependencies are injectable so tests can replace any boundary without
        # changing the orchestration code.
        self.workspace = workspace or InMemoryWorkspace()
        self.planner = planner or CodingPlanner()
        self.test_runner = test_runner or DeterministicTestRunner()
        self.checkpoints = checkpoint_store or CheckpointStore()

    def run(self, request: CodingRequest) -> CodingResult:
        """Sequence 02-14: execute the coding-agent control path.

        Purpose: enforce idempotency, request policy, context loading, patch
        planning, plan policy, review gates, staged tests, commit, and stable
        response shaping.
        """

        # Sequence 03 / Gate 0: replay repeated idempotency keys before any
        # planning or patch staging can repeat work.
        replayed = self.checkpoints.get_result(request.idempotency_key)
        if replayed:
            return replayed

        trace_id = f"trace_{uuid4().hex[:12]}"
        run_id = f"run_{uuid4().hex[:12]}"
        checkpoints = [checkpoint(1, "started", "coding request accepted by service")]

        # Sequence 04 / Gate 1: request policy blocks unsafe goals and sensitive
        # paths before the workspace is read.
        request_decision = evaluate_request(request)
        if not request_decision.allowed:
            result = self._result(
                request=request,
                run_id=run_id,
                status="policy_denied",
                output={"message": "request denied before workspace context loading"},
                decision=request_decision,
                plan=None,
                test_results=[],
                checkpoints=[*checkpoints, checkpoint(2, "stopped", "request policy denied coding workflow")],
                trace_id=trace_id,
            )
            self.checkpoints.save_result(request.idempotency_key, result)
            return result

        # Sequence 06: load explicit file context. The planner only sees these
        # files, which keeps workspace scope bounded and auditable.
        contexts = self.workspace.snapshot(request.target_files)
        checkpoints.append(checkpoint(2, "context_loaded", f"{len(contexts)} file contexts loaded"))

        # Sequence 07: generate an inspectable change plan. This is proposed
        # intent, not permission to write files.
        plan = self.planner.plan(request, contexts)
        checkpoints.append(checkpoint(3, "planned", f"{len(plan.changes)} file changes proposed"))

        # Sequence 08 / Gate 2: inspect the generated plan before staging.
        plan_decision = evaluate_plan(plan, request)
        decision = merge_decisions(request_decision, plan_decision)
        if not decision.allowed:
            result = self._result(
                request=request,
                run_id=run_id,
                status="policy_denied",
                output={"message": "generated plan violated deterministic policy"},
                decision=decision,
                plan=plan,
                test_results=[],
                checkpoints=[*checkpoints, checkpoint(4, "stopped", "plan policy denied coding workflow")],
                trace_id=trace_id,
            )
            self.checkpoints.save_result(request.idempotency_key, result)
            return result

        # Sequence 09 / Gate 3: high-risk or destructive changes return a patch
        # plan but do not stage or commit. A human review flow would approve or
        # reject this in production.
        if decision.review_required:
            result = self._result(
                request=request,
                run_id=run_id,
                status="waiting_review",
                output={
                    "message": "human approval required before patch application",
                    "changed_files": [change.path for change in plan.changes],
                },
                decision=decision,
                plan=plan,
                test_results=[],
                checkpoints=[*checkpoints, checkpoint(4, "waiting_review", "review required before staging patch")],
                trace_id=trace_id,
            )
            self.checkpoints.save_result(request.idempotency_key, result)
            return result

        # Gate 4: default mode proposes a patch only. This mirrors pull-request
        # oriented coding agents where humans inspect the diff before applying.
        if not request.auto_apply:
            result = self._result(
                request=request,
                run_id=run_id,
                status="patch_proposed",
                output={
                    "message": "patch proposed; set auto_apply=True to stage and test in this lab",
                    "changed_files": [change.path for change in plan.changes],
                },
                decision=decision,
                plan=plan,
                test_results=[],
                checkpoints=[*checkpoints, checkpoint(4, "patch_proposed", "patch returned without workspace commit")],
                trace_id=trace_id,
            )
            self.checkpoints.save_result(request.idempotency_key, result)
            return result

        # Sequence 10: stage the patch in memory. The live workspace remains
        # unchanged until tests pass.
        staged_files = self.workspace.stage(plan.changes)
        changed_paths = [change.path for change in plan.changes]
        checkpoints.append(checkpoint(4, "staged", f"{len(changed_paths)} files staged"))

        # Sequence 11 / Gate 5: run deterministic checks before commit.
        test_results = self.test_runner.run(staged_files, changed_paths)
        if any(result.status != "passed" for result in test_results):
            result = self._result(
                request=request,
                run_id=run_id,
                status="tests_failed",
                output={"message": "staged patch failed checks and was not committed"},
                decision=decision,
                plan=plan,
                test_results=test_results,
                checkpoints=[*checkpoints, checkpoint(5, "stopped", "tests failed before commit")],
                trace_id=trace_id,
            )
            self.checkpoints.save_result(request.idempotency_key, result)
            return result

        # Sequence 13: commit only after policy and tests pass.
        self.workspace.commit(staged_files)
        result = self._result(
            request=request,
            run_id=run_id,
            status="completed",
            output={
                "message": "patch applied after policy and tests passed",
                "changed_files": changed_paths,
                "workspace_write_count": self.workspace.write_count,
            },
            decision=decision,
            plan=plan,
            test_results=test_results,
            checkpoints=[*checkpoints, checkpoint(5, "completed", "workspace committed after checks passed")],
            trace_id=trace_id,
        )
        self.checkpoints.save_result(request.idempotency_key, result)
        return result

    def _result(
        self,
        request: CodingRequest,
        run_id: str,
        status: str,
        output: dict,
        decision: PolicyDecision,
        plan: ChangePlan | None,
        test_results: list[TestResult],
        checkpoints: list[Checkpoint],
        trace_id: str,
    ) -> CodingResult:
        """Build the stable terminal response object."""

        return CodingResult(
            request_id=request.request_id,
            run_id=run_id,
            status=status,
            output=output,
            policy_decision=decision,
            plan=plan,
            test_results=test_results,
            checkpoints=checkpoints,
            trace_id=trace_id,
        )
