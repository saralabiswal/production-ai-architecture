"""Tool registry and deterministic local tools for Agent Workflow."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Any, Callable

from .schemas import PlanStep, ToolResult

ToolFunction = Callable[[dict[str, Any]], dict[str, Any]]


class ToolExecutor:
    """Executes deterministic local tools through a small registry.

    Production agent systems may call SaaS APIs, databases, browsers, code
    runners, or ticketing systems. The registry pattern keeps that integration
    behind a narrow contract so policy can reason about tool names.
    """

    def __init__(self) -> None:
        """Register the tools this workflow can execute.

        Purpose: real agent systems call external APIs. This MVP keeps tools
        local and deterministic while preserving the production registry shape.
        """

        # `call_counts` lets tests prove that denied, review, or replay paths do
        # not accidentally execute tools.
        #
        # Example:
        #   waiting_review path -> call_counts remains {}
        #   happy path -> {"search_knowledge": 1, "draft_response": 1}
        self.call_counts: dict[str, int] = {}

        # The registry maps stable tool names from `PlanStep.tool_name` to local
        # Python functions.
        #
        # Example:
        #   step.tool_name = "draft_response"
        #   self._tools["draft_response"] -> self._draft_response
        self._tools: dict[str, ToolFunction] = {
            "search_knowledge": self._search_knowledge,
            "draft_response": self._draft_response,
            "create_ticket": self._create_ticket,
        }

    @property
    def names(self) -> set[str]:
        """Return tool names so plan policy can enforce an allowlist."""

        return set(self._tools)

    def execute(self, step: PlanStep) -> ToolResult:
        """Sequence 11f-12f: execute one approved tool step.

        Purpose: convert an inspectable `PlanStep` into a `ToolResult` through
        the registry after request and plan policy have passed.
        """

        # Look up the function by the planned tool name. Plan policy already
        # checked that this tool is allowed before `execute()` is called.
        #
        # Example:
        #   step.tool_name = "search_knowledge"
        #   tool = self._search_knowledge
        tool = self._tools[step.tool_name]

        # Increment the count before returning so tests can verify exact tool
        # execution behavior.
        self.call_counts[step.tool_name] = self.call_counts.get(step.tool_name, 0) + 1

        # Execute the local tool and wrap its output in the common `ToolResult`
        # shape used by workflow results.
        return ToolResult(
            step_id=step.step_id,
            tool_name=step.tool_name,
            status="completed",
            output=tool(step.input),
        )

    def _search_knowledge(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Local stand-in for a knowledge search tool."""

        goal = str(payload["goal"])
        # This imitates a retrieval/search system. It returns a deterministic
        # match so tests can assert exact behavior.
        return {
            "matches": [
                {
                    "title": "Support Playbook",
                    "summary": f"Relevant operating guidance for: {goal[:80]}",
                }
            ]
        }

    def _draft_response(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Local stand-in for a response drafting tool."""

        goal = str(payload["goal"])
        # This imitates a Large Language Model drafting step without making a
        # network call. The output shape looks like a real tool response.
        return {
            "draft": f"Draft response prepared for goal: {goal}",
            "requires_final_review": False,
        }

    def _create_ticket(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Local stand-in for a side-effecting ticket creation tool."""

        # This imitates a side-effecting operation. In production this would
        # create a ticket in an external system and require idempotency.
        return {
            "ticket_id": f"TCK-{abs(hash(payload['goal'])) % 10000:04d}",
            "status": "created",
        }
