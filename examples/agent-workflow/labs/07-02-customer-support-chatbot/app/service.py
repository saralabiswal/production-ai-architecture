"""Main orchestration for the Customer Support Chatbot lab.

Learning comment format:
- Sequence XX: maps code to `docs/diagrams/customer-support-chatbot/code-calling-sequence.md`.
- Gate N: marks an explicit chatbot control point.
- Purpose: explains why the method exists in the architecture.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from uuid import uuid4

from .conversation import ConversationStore, checkpoint
from .intent import IntentClassifier
from .knowledge import SupportKnowledgeBase
from .policy import evaluate_action, evaluate_request
from .schemas import (
    Checkpoint,
    IntentResult,
    KnowledgeArticle,
    PolicyDecision,
    SupportRequest,
    SupportResponse,
    ToolAction,
    ToolResult,
)
from .tools import SupportActionPlanner, SupportToolExecutor


class CustomerSupportChatbotService:
    """Run one bounded customer-support chatbot turn."""

    def __init__(
        self,
        conversations: ConversationStore | None = None,
        intent_classifier: IntentClassifier | None = None,
        knowledge_base: SupportKnowledgeBase | None = None,
        action_planner: SupportActionPlanner | None = None,
        tools: SupportToolExecutor | None = None,
    ) -> None:
        """Wire state, classifier, retrieval, action planner, and tools."""

        self.conversations = conversations or ConversationStore()
        self.intent_classifier = intent_classifier or IntentClassifier()
        self.knowledge_base = knowledge_base or SupportKnowledgeBase()
        self.action_planner = action_planner or SupportActionPlanner()
        self.tools = tools or SupportToolExecutor()

    def handle(self, request: SupportRequest) -> SupportResponse:
        """Sequence 02-16: execute the support-chatbot control path."""

        # Sequence 03 / Gate 0: repeated idempotency keys return the original
        # terminal result before tools can create duplicate tickets or refunds.
        replayed = self.conversations.get_result(request.idempotency_key)
        if replayed:
            return replayed

        trace_id = f"trace_{uuid4().hex[:12]}"
        run_id = f"run_{uuid4().hex[:12]}"
        checkpoints = [checkpoint(1, "started", "support message accepted by service")]

        # Sequence 04 / Gate 1: request policy blocks sensitive data and routes
        # explicit human-handoff requests before intent and tool work.
        request_decision = evaluate_request(request)
        if not request_decision.allowed:
            result = self._result(
                request=request,
                run_id=run_id,
                status="policy_denied",
                answer="I cannot process sensitive information in this chat. Please use the secure support channel.",
                intent=None,
                decision=request_decision,
                knowledge=[],
                proposed_action=None,
                tool_result=None,
                checkpoints=[*checkpoints, checkpoint(2, "stopped", "request policy denied support turn")],
                trace_id=trace_id,
            )
            self.conversations.save_result(request.idempotency_key, result)
            return result

        # Sequence 05: load conversation state before classification. This lets
        # short follow-up messages use previous intent where policy permits it.
        state = self.conversations.load(request.conversation_id)
        checkpoints.append(checkpoint(2, "state_loaded", f"{len(state.messages)} previous messages loaded"))

        # Sequence 06 / Gate 2: classify into a bounded support intent.
        intent = self.intent_classifier.classify(request, state)
        checkpoints.append(checkpoint(3, "intent_classified", f"intent={intent.intent} confidence={intent.confidence}"))

        # Sequence 07 / Gate 3: retrieve support knowledge before answering.
        knowledge = self.knowledge_base.retrieve(request, intent)
        checkpoints.append(checkpoint(4, "knowledge_loaded", f"{len(knowledge)} support articles retrieved"))

        # Explicit handoff requests still load state/knowledge so the answer can
        # explain what happened, but no tools execute.
        if request_decision.handoff_required:
            result = self._result(
                request=request,
                run_id=run_id,
                status="waiting_handoff",
                answer=self._handoff_answer(intent, knowledge),
                intent=intent,
                decision=request_decision,
                knowledge=knowledge,
                proposed_action=None,
                tool_result=None,
                checkpoints=[*checkpoints, checkpoint(5, "waiting_handoff", "request policy routed to human support")],
                trace_id=trace_id,
            )
            self._persist(request, result, intent, None)
            return result

        # Sequence 09: propose an action such as order lookup, refund workflow,
        # or ticket creation. Proposal is not execution.
        proposed_action = self.action_planner.plan(request, intent)
        checkpoints.append(
            checkpoint(5, "action_planned", proposed_action.tool_name if proposed_action else "no tool action")
        )

        # Sequence 11 / Gate 4: policy checks the proposed side effect.
        action_decision = evaluate_action(request, proposed_action, intent.intent)
        if action_decision.handoff_required:
            result = self._result(
                request=request,
                run_id=run_id,
                status="waiting_handoff",
                answer=self._handoff_answer(intent, knowledge),
                intent=intent,
                decision=action_decision,
                knowledge=knowledge,
                proposed_action=proposed_action,
                tool_result=None,
                checkpoints=[*checkpoints, checkpoint(6, "waiting_handoff", "action policy routed to human support")],
                trace_id=trace_id,
            )
            self._persist(request, result, intent, None)
            return result

        # Sequence 12 / Gate 5: execute the approved tool, if any.
        tool_result = self.tools.execute(proposed_action) if proposed_action else None
        if tool_result:
            checkpoints.append(checkpoint(6, "tool_completed", f"{tool_result.tool_name} {tool_result.status}"))

        # Sequence 13-16: draft the final answer, persist conversation state,
        # save idempotency result, and return one stable response shape.
        answer = self._answer(intent, knowledge, tool_result)
        result = self._result(
            request=request,
            run_id=run_id,
            status="completed",
            answer=answer,
            intent=intent,
            decision=action_decision,
            knowledge=knowledge,
            proposed_action=proposed_action,
            tool_result=tool_result,
            checkpoints=[*checkpoints, checkpoint(len(checkpoints) + 1, "completed", "support response completed")],
            trace_id=trace_id,
        )
        self._persist(request, result, intent, tool_result)
        return result

    def _answer(
        self,
        intent: IntentResult,
        knowledge: list[KnowledgeArticle],
        tool_result: ToolResult | None,
    ) -> str:
        """Sequence 13: draft a deterministic grounded support answer."""

        article_text = knowledge[0].text if knowledge else "I can help with that."
        citation = f" [{knowledge[0].article_id}]" if knowledge else ""

        if tool_result and tool_result.tool_name == "lookup_order":
            return (
                f"Your order is {tool_result.output['order_status']} with ETA "
                f"{tool_result.output['eta']}. Tracking ID: {tool_result.output['tracking_id']}.{citation}"
            )
        if tool_result and tool_result.tool_name == "create_ticket":
            return f"I created support ticket {tool_result.output['ticket_id']} for a specialist to review.{citation}"
        if tool_result and tool_result.tool_name == "start_refund":
            return f"I started refund case {tool_result.output['refund_case_id']} for review.{citation}"
        if intent.intent == "general_question":
            return f"{article_text} If you want, I can route this to a support specialist.{citation}"
        return f"{article_text}{citation}"

    def _handoff_answer(self, intent: IntentResult, knowledge: list[KnowledgeArticle]) -> str:
        """Build a clear human-handoff answer without executing tools."""

        article_id = knowledge[0].article_id if knowledge else "support_policy"
        return (
            "I am routing this conversation to a human support specialist before "
            f"taking further action. Reference: {article_id}. Intent: {intent.intent}."
        )

    def _persist(
        self,
        request: SupportRequest,
        result: SupportResponse,
        intent: IntentResult,
        tool_result: ToolResult | None,
    ) -> None:
        """Sequence 15-16: persist conversation state and idempotency result."""

        ticket_id = None
        if tool_result and "ticket_id" in tool_result.output:
            ticket_id = str(tool_result.output["ticket_id"])
        self.conversations.append(
            conversation_id=request.conversation_id,
            user_text=request.message,
            assistant_text=result.answer,
            last_intent=intent.intent,
            open_ticket_id=ticket_id,
        )
        self.conversations.save_result(request.idempotency_key, result)

    def _result(
        self,
        request: SupportRequest,
        run_id: str,
        status: str,
        answer: str,
        intent: IntentResult | None,
        decision: PolicyDecision,
        knowledge: list[KnowledgeArticle],
        proposed_action: ToolAction | None,
        tool_result: ToolResult | None,
        checkpoints: list[Checkpoint],
        trace_id: str,
    ) -> SupportResponse:
        """Build the stable terminal response object."""

        return SupportResponse(
            request_id=request.request_id,
            conversation_id=request.conversation_id,
            run_id=run_id,
            status=status,
            answer=answer,
            intent=intent,
            policy_decision=decision,
            knowledge=knowledge,
            proposed_action=proposed_action,
            tool_result=tool_result,
            checkpoints=checkpoints,
            trace_id=trace_id,
        )
