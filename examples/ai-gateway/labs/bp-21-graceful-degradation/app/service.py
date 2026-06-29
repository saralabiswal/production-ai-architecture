"""Main orchestration for graceful degradation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .cache import ResponseCache
from .model import DeterministicModelClient, ModelUnavailable
from .review import ReviewQueue
from .schemas import DegradationRequest, DegradationResponse
from .template import TemplateResponder


class GracefulDegradationService:
    """Serve a request with the best allowed fallback when the model is down."""

    def __init__(
        self,
        model: DeterministicModelClient | None = None,
        cache: ResponseCache | None = None,
        template: TemplateResponder | None = None,
        review: ReviewQueue | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.model = model or DeterministicModelClient()
        self.cache = cache or ResponseCache()
        self.template = template or TemplateResponder()
        self.review = review or ReviewQueue()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, DegradationResponse] = {}

    def handle(self, request: DegradationRequest) -> DegradationResponse:
        """Sequence 01-08: model first, then approved fallback ladder."""

        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        try:
            result = self.model.generate(request)
        except ModelUnavailable:
            return self._fallback(request)

        self.cache.put(request, result.text)
        return self._finish(request, "completed", "model", result.text, ["model_succeeded"], None)

    def _fallback(self, request: DegradationRequest) -> DegradationResponse:
        """Apply fallback order: cache, template, review, unavailable."""

        if request.allow_cached and not request.require_fresh:
            cached = self.cache.get(request)
            if cached:
                return self._finish(request, "degraded", "cache", cached, ["model_unavailable", "cached_response_used"], None)

        if self.review.high_risk(request):
            ticket = self.review.enqueue(request, "high_risk_model_unavailable")
            return self._finish(
                request,
                "queued_review",
                "human_review",
                "A reviewer will handle this request because the model is unavailable.",
                ["model_unavailable", "high_risk_review_required"],
                ticket.ticket_id,
            )

        if request.allow_template and not request.require_fresh:
            text = self.template.compose(request)
            return self._finish(request, "degraded", "template", text, ["model_unavailable", "template_response_used"], None)

        return self._finish(request, "unavailable", "none", "", ["model_unavailable", "no_allowed_fallback"], None)

    def _finish(
        self,
        request: DegradationRequest,
        status: str,
        source: str,
        text: str,
        reason_codes: list[str],
        review_ticket_id: str | None,
    ) -> DegradationResponse:
        """Write audit and save idempotency result in one place."""

        event = self.audit.write(request, status, source, reason_codes)
        response = DegradationResponse(
            request_id=request.request_id,
            status=status,
            source=source,
            text=text,
            reason_codes=list(reason_codes),
            review_ticket_id=review_ticket_id,
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        return response
