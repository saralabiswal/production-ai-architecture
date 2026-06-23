"""Main orchestration for the multi-tenant chatbot platform."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .knowledge import TenantKnowledgeBase
from .policy import evaluate_request
from .responder import TenantResponder
from .schemas import ChatRequest, ChatbotResponse
from .tenants import MessageQuota, TenantRegistry


class MultiTenantChatbotService:
    """Serve chatbot requests while preserving tenant isolation."""

    def __init__(
        self,
        tenants: TenantRegistry | None = None,
        quota: MessageQuota | None = None,
        knowledge: TenantKnowledgeBase | None = None,
        responder: TenantResponder | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.tenants = tenants or TenantRegistry()
        self.quota = quota or MessageQuota()
        self.knowledge = knowledge or TenantKnowledgeBase()
        self.responder = responder or TenantResponder()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, ChatbotResponse] = {}

    def chat(self, request: ChatRequest) -> ChatbotResponse:
        """Sequence 01-08: tenant policy, quota, knowledge, answer, audit."""

        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        config = self.tenants.get(request.tenant_id)
        policy_errors = evaluate_request(request, config)
        if policy_errors:
            return self._finish(request, "policy_denied", "", [], policy_errors)

        if not self.quota.reserve(request.tenant_id, config.monthly_message_quota):
            return self._finish(request, "quota_denied", "", [], ["tenant_message_quota_exceeded"])

        articles = self.knowledge.search(request)
        answer = self.responder.compose(request, config, articles)
        article_ids = [article.article_id for article in articles]
        reasons = ["tenant_knowledge_used"] if articles else ["no_tenant_knowledge_match"]
        return self._finish(request, "answered", answer, article_ids, reasons)

    def _finish(
        self,
        request: ChatRequest,
        status: str,
        answer: str,
        article_ids: list[str],
        reason_codes: list[str],
    ) -> ChatbotResponse:
        """Write audit and save idempotency result in one place."""

        event = self.audit.write(request, status, article_ids, reason_codes)
        response = ChatbotResponse(
            request_id=request.request_id,
            status=status,
            answer=answer,
            tenant_id=request.tenant_id,
            article_ids=list(article_ids),
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        return response
