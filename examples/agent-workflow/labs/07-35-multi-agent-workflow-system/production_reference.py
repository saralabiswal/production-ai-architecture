"""Production reference sketch for a multi-agent workflow system."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class WorkflowStateStore(Protocol):
    def save_transition(self, workflow_id: str, transition: dict) -> None:
        """Persist plan, task, result, review, and completion state."""


class TaskScheduler(Protocol):
    def enqueue_ready_tasks(self, workflow_id: str, plan: dict) -> None:
        """Schedule tasks whose dependencies are satisfied."""


class AgentRuntime(Protocol):
    def execute(self, task: dict, context: dict) -> dict:
        """Run one role-specific agent with bounded tools and budgets."""


class ConflictDetector(Protocol):
    def evaluate(self, results: list[dict]) -> dict:
        """Return consistency status, conflicts, and review reasons."""


class HumanReviewWorkflow(Protocol):
    def create_packet(self, workflow_id: str, conflicts: list[dict]) -> str:
        """Create review packet for unresolved agent conflicts."""


class WorkflowAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist workflow trace, task outputs, conflicts, and decisions."""


# Production path:
# 1. Validate request policy and create a versioned plan.
# 2. Persist task graph and schedule dependency-ready tasks.
# 3. Execute role-specific agents with tool and budget controls.
# 4. Validate outputs and detect conflicts across agents.
# 5. Route unresolved conflicts to human review.
# 6. Audit plan, task results, decisions, review actions, and replay metadata.
