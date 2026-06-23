"""Deterministic tools for the Email Assistant lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ToolAction, ToolResult


class EmailToolExecutor:
    """Execute approved email-assistant side effects."""

    def __init__(self) -> None:
        self.executed_actions: list[ToolAction] = []

    def execute(self, action: ToolAction) -> ToolResult:
        """Sequence 11: execute an approved tool action.

        The lab intentionally has no `send_email` tool. Drafting and proposing
        safe side effects are enough to teach the bounded-autonomy pattern.
        """

        self.executed_actions.append(action)
        if action.tool_name == "create_calendar_hold":
            return ToolResult(
                tool_name=action.tool_name,
                status="completed",
                output={"calendar_hold_id": f"hold_{action.parameters['message_id']}"},
            )
        if action.tool_name == "create_task":
            return ToolResult(
                tool_name=action.tool_name,
                status="completed",
                output={"task_id": f"task_{action.parameters['message_id']}", "queue": action.parameters["queue"]},
            )
        return ToolResult(action.tool_name, "skipped", {"reason": "unknown_tool"})
