"""Support tool planning and execution for the chatbot lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import IntentResult, SupportRequest, ToolAction, ToolResult


class SupportActionPlanner:
    """Turn a classified support intent into an optional tool action."""

    def plan(self, request: SupportRequest, intent: IntentResult) -> ToolAction | None:
        """Sequence 09: propose a support action before policy checks."""

        if intent.intent == "order_status":
            return ToolAction(
                tool_name="lookup_order",
                purpose="Retrieve latest shipment status for the customer.",
                input={"user_id": request.user_id},
                requires_authentication=True,
            )
        if intent.intent == "refund_policy" and any(
            phrase in request.message.lower()
            for phrase in {"start refund", "request refund", "refund my", "return my order"}
        ):
            return ToolAction(
                tool_name="start_refund",
                purpose="Start a refund review workflow for an eligible order.",
                input={"user_id": request.user_id, "conversation_id": request.conversation_id},
                requires_authentication=True,
                requires_review=request.customer_tier != "premium",
            )
        if intent.intent in {"technical_issue", "refund_exception", "account_closure"}:
            return ToolAction(
                tool_name="create_ticket",
                purpose="Create a human-owned support ticket.",
                input={"user_id": request.user_id, "intent": intent.intent},
                requires_review=False,
            )
        return None


class SupportToolExecutor:
    """Execute approved support tools with deterministic outputs."""

    def __init__(self) -> None:
        """Initialize call counters used by tests."""

        self.call_counts: dict[str, int] = {}

    def execute(self, action: ToolAction) -> ToolResult:
        """Sequence 12 / Gate 5: execute one approved support action."""

        self.call_counts[action.tool_name] = self.call_counts.get(action.tool_name, 0) + 1

        if action.tool_name == "lookup_order":
            return ToolResult(
                tool_name=action.tool_name,
                status="completed",
                output={"order_status": "shipped", "eta": "2026-06-25", "tracking_id": "trk_demo_123"},
            )
        if action.tool_name == "start_refund":
            return ToolResult(
                tool_name=action.tool_name,
                status="queued",
                output={"refund_case_id": "refund_demo_123", "state": "pending_review"},
            )
        if action.tool_name == "create_ticket":
            return ToolResult(
                tool_name=action.tool_name,
                status="created",
                output={"ticket_id": "case_demo_123", "queue": "support_escalation"},
            )
        return ToolResult(tool_name=action.tool_name, status="unknown_tool", output={})
