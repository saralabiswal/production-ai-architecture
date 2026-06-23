"""Main orchestration for the AI-powered Email Assistant lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace
from uuid import uuid4

from .audit import AuditLog
from .context import EmailContextStore
from .drafting import EmailDraftComposer
from .intent import EmailIntentClassifier
from .mailbox import MailboxStore
from .planner import EmailActionPlanner
from .policy import evaluate_action, evaluate_request
from .schemas import (
    AuditEvent,
    EmailAssistantResponse,
    EmailDraft,
    EmailMessage,
    EmailRequest,
    IntentResult,
    PolicyDecision,
    ToolAction,
    ToolResult,
)
from .tools import EmailToolExecutor


class EmailAssistantService:
    """Run one bounded email-assistant workflow."""

    def __init__(
        self,
        mailbox: MailboxStore | None = None,
        intent_classifier: EmailIntentClassifier | None = None,
        context_store: EmailContextStore | None = None,
        planner: EmailActionPlanner | None = None,
        tools: EmailToolExecutor | None = None,
        composer: EmailDraftComposer | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.mailbox = mailbox or MailboxStore()
        self.intent_classifier = intent_classifier or EmailIntentClassifier()
        self.context_store = context_store or EmailContextStore()
        self.planner = planner or EmailActionPlanner()
        self.tools = tools or EmailToolExecutor()
        self.composer = composer or EmailDraftComposer()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, EmailAssistantResponse] = {}

    def ingest(self, messages: list[EmailMessage]) -> None:
        """Sequence 02: load messages into the mailbox store."""

        self.mailbox.add(messages)

    def handle(self, request: EmailRequest) -> EmailAssistantResponse:
        """Sequence 03-16: execute one email-assistant workflow.

        Purpose: keep the assistant bounded: idempotency, request policy, intent
        classification, context retrieval, action planning, action policy,
        approved tools, draft creation, audit, and stable response shape.
        """

        # Gate 0: retries return the same terminal result and do not create
        # duplicate tasks or calendar holds.
        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        trace_id = f"trace_{uuid4().hex[:12]}"
        message = self.mailbox.get(request.message_id)

        # Gate 1: request policy validates the message and requested autonomy
        # before classification, planning, or tool execution.
        request_decision = evaluate_request(request, message)
        if not request_decision.allowed:
            status = "waiting_review" if request_decision.review_required else "policy_denied"
            return self._finish(
                request=request,
                message=message,
                status=status,
                intent=None,
                draft=None,
                proposed_action=None,
                tool_result=None,
                decision=request_decision,
                trace_id=trace_id,
            )

        assert message is not None

        # Sequence 06-07: classify intent and retrieve safe drafting context.
        intent = self.intent_classifier.classify(message)
        context = self.context_store.retrieve(message, intent)

        # Sequence 09: propose side effects. This still does not execute tools.
        proposed_action = self.planner.plan(message, intent)

        # Gate 3: action policy blocks sensitive work and disallowed tools.
        action_decision = evaluate_action(request, message, intent, proposed_action)
        if not action_decision.allowed:
            status = "waiting_review" if action_decision.review_required else "policy_denied"
            return self._finish(
                request=request,
                message=message,
                status=status,
                intent=intent,
                draft=None,
                proposed_action=proposed_action,
                tool_result=None,
                decision=action_decision,
                trace_id=trace_id,
            )

        # Sequence 11: execute approved tool actions. The lab only supports safe
        # side effects; it never sends email automatically.
        tool_result = self.tools.execute(proposed_action) if proposed_action else None

        # Sequence 12: compose a draft for the user to review and send.
        draft = self.composer.compose(message, intent, context, tool_result)
        return self._finish(
            request=request,
            message=message,
            status="completed",
            intent=intent,
            draft=draft,
            proposed_action=proposed_action,
            tool_result=tool_result,
            decision=action_decision,
            trace_id=trace_id,
        )

    def _finish(
        self,
        request: EmailRequest,
        message: EmailMessage | None,
        status: str,
        intent: IntentResult | None,
        draft: EmailDraft | None,
        proposed_action: ToolAction | None,
        tool_result: ToolResult | None,
        decision: PolicyDecision,
        trace_id: str,
    ) -> EmailAssistantResponse:
        """Sequence 15-16: save terminal result, audit it, and return response."""

        response = EmailAssistantResponse(
            request_id=request.request_id,
            status=status,
            intent=intent,
            draft=draft,
            proposed_action=proposed_action,
            tool_result=tool_result,
            reason_codes=list(decision.reason_codes),
            trace_id=trace_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        self.audit.write(
            AuditEvent(
                request_id=request.request_id,
                user_id=request.user.user_id,
                message_id=message.message_id if message else request.message_id,
                status=status,
                intent=intent.intent if intent else None,
                tool_name=proposed_action.tool_name if proposed_action else None,
                reason_codes=list(decision.reason_codes),
            )
        )
        return response
