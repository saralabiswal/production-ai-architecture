"""Plan bounded email-assistant actions."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import EmailMessage, IntentResult, ToolAction


class EmailActionPlanner:
    """Convert intent into a proposed tool action."""

    def plan(self, message: EmailMessage, intent: IntentResult) -> ToolAction | None:
        """Sequence 09: propose one safe side effect, if useful.

        Purpose: the planner proposes work. Policy decides whether that work can
        run. This separation is central to bounded autonomy.
        """

        if intent.intent == "meeting_request":
            return ToolAction(
                "create_calendar_hold",
                {"message_id": message.message_id, "duration_minutes": "30"},
            )
        if intent.intent == "finance_review":
            return ToolAction(
                "create_task",
                {"message_id": message.message_id, "queue": "finance_review"},
            )
        if intent.intent == "sensitive_request":
            return ToolAction(
                "create_task",
                {"message_id": message.message_id, "queue": "human_review"},
                requires_review=True,
            )
        return None
