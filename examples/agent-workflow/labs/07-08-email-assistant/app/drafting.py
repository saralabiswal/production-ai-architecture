"""Deterministic email drafting boundary."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ContextSnippet, EmailDraft, EmailMessage, IntentResult, ToolResult


class EmailDraftComposer:
    """Compose a safe draft from intent, context, and approved tool output."""

    def compose(
        self,
        message: EmailMessage,
        intent: IntentResult,
        context: list[ContextSnippet],
        tool_result: ToolResult | None,
    ) -> EmailDraft:
        """Sequence 12: create a draft reply without sending it."""

        citations = [snippet.snippet_id for snippet in context]
        signature = next((snippet.text for snippet in context if snippet.snippet_id == "signature"), "Regards")

        if intent.intent == "meeting_request":
            hold = ""
            if tool_result and "calendar_hold_id" in tool_result.output:
                hold = f" I created tentative hold {tool_result.output['calendar_hold_id']}."
            body = f"Thanks for reaching out. I can meet Tuesday morning or Wednesday afternoon.{hold}\n\n{signature}"
        elif intent.intent == "finance_review":
            task = ""
            if tool_result and "task_id" in tool_result.output:
                task = f" I opened finance review task {tool_result.output['task_id']}."
            body = f"Thanks for sending this. Our Finance team will review the invoice before payment.{task}\n\n{signature}"
        elif intent.intent == "customer_question":
            body = f"Thanks for the question. I am checking the request and will follow up with the missing detail.\n\n{signature}"
        elif intent.intent == "low_value":
            body = f"Thanks. No reply is needed for this message.\n\n{signature}"
        else:
            body = f"Thanks for the note. I will review and follow up.\n\n{signature}"

        return EmailDraft(
            subject=f"Re: {message.subject}",
            body=body,
            to=[message.sender],
            citations=citations,
        )
