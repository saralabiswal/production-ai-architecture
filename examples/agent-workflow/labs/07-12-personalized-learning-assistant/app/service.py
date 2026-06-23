"""Main orchestration for the Personalized Learning Assistant lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .assessment import DiagnosticAssessor
from .audit import AuditLog
from .catalog import LearningCatalog
from .planner import AdaptiveLearningPlanner
from .policy import evaluate_request
from .progress import ProgressStore
from .schemas import LearningAssistantResult, LearningRequest
from .tutor import TutorComposer


class PersonalizedLearningAssistantService:
    """Run one personalized learning turn through bounded agent gates."""

    def __init__(
        self,
        assessor: DiagnosticAssessor | None = None,
        catalog: LearningCatalog | None = None,
        planner: AdaptiveLearningPlanner | None = None,
        tutor: TutorComposer | None = None,
        progress: ProgressStore | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.assessor = assessor or DiagnosticAssessor()
        self.catalog = catalog or LearningCatalog()
        self.planner = planner or AdaptiveLearningPlanner()
        self.tutor = tutor or TutorComposer()
        self.progress = progress or ProgressStore()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, LearningAssistantResult] = {}

    def handle(self, request: LearningRequest) -> LearningAssistantResult:
        """Sequence 02-14: serve one personalized tutoring request."""

        # Gate 0: retries return the original result without duplicate progress
        # or audit events.
        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        # Gate 1: learning consent, supported mode, and academic-integrity policy
        # run before assessment or tutoring.
        policy_errors = evaluate_request(request)
        if policy_errors:
            return self._finish(
                request,
                status="policy_denied",
                assessment=None,
                plan=None,
                tutor_response=None,
                progress_update=None,
                reason_codes=policy_errors,
            )

        assessment = self.assessor.assess(request)
        resources = self.catalog.recommend(assessment.target_skill, assessment.level)
        plan = self.planner.plan(request.learner, assessment, resources)
        tutor_response = self.tutor.compose(request, plan, resources)
        progress_update = self.progress.update(request.learner.learner_id, assessment, plan)

        return self._finish(
            request,
            status="completed",
            assessment=assessment,
            plan=plan,
            tutor_response=tutor_response,
            progress_update=progress_update,
            reason_codes=plan.reason_codes,
        )

    def _finish(
        self,
        request: LearningRequest,
        status: str,
        assessment,
        plan,
        tutor_response,
        progress_update,
        reason_codes: list[str],
    ) -> LearningAssistantResult:
        """Sequence 13-14: audit, save idempotency result, and return response."""

        event = self.audit.write(request, status, reason_codes)
        result = LearningAssistantResult(
            request_id=request.request_id,
            status=status,
            assessment=assessment,
            plan=plan,
            tutor_response=tutor_response,
            progress_update=progress_update,
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = result
        return result
