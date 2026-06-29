"""Dependency scheduler for multi-agent plans."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .agents import AgentRegistry
from .schemas import AgentResult, WorkflowPlan, WorkflowRequest


class AgentScheduler:
    """Execute tasks only after their dependencies are complete."""

    def __init__(self, registry: AgentRegistry | None = None) -> None:
        self.registry = registry or AgentRegistry()

    def run(self, request: WorkflowRequest, plan: WorkflowPlan) -> tuple[str, list[AgentResult], list[str]]:
        """Sequence 04-06: execute the task graph."""

        pending = list(plan.tasks)
        completed: dict[str, AgentResult] = {}
        ordered_results: list[AgentResult] = []
        reasons: list[str] = []

        # This loop is a compact topological scheduler. It repeatedly finds a
        # task whose dependencies are complete, runs the assigned agent, and
        # records the result on the workflow blackboard.
        while pending:
            progress = False
            for task in list(pending):
                if not all(dependency in completed for dependency in task.depends_on):
                    continue

                agent = self.registry.get(task.role)
                if agent is None:
                    return "blocked", ordered_results, [*reasons, f"missing_agent:{task.role}"]

                prior_results = [completed[dependency] for dependency in task.depends_on]
                result = agent.run(request, task, prior_results)
                completed[task.task_id] = result
                ordered_results.append(result)
                reasons.extend(result.reason_codes)
                pending.remove(task)
                progress = True

            if not progress:
                return "blocked", ordered_results, [*reasons, "dependency_cycle_or_missing_result"]

        return "completed", ordered_results, reasons
