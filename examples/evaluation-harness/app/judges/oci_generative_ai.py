"""Optional OCI Generative AI model judge for the Evaluation Harness example.

Actual OCI Python SDK API shown here:

    response = client.chat(
        models.ChatDetails(
            compartment_id="ocid1.compartment.oc1...",
            serving_mode=models.OnDemandServingMode(model_id="MODEL_ID"),
            chat_request=models.GenericChatRequest(
                api_format=models.GenericChatRequest.API_FORMAT_GENERIC,
                messages=[
                    models.SystemMessage(
                        content=[models.TextContent(text="Return JSON verdicts.")]
                    ),
                    models.UserMessage(
                        content=[models.TextContent(text="Case and output...")]
                    ),
                ],
                max_tokens=400,
                temperature=0.0,
            ),
        )
    )

API docs used for actual implementation:
- `GenerativeAiInferenceClient.chat`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/generative_ai_inference/client/oci.generative_ai_inference.GenerativeAiInferenceClient.html#oci.generative_ai_inference.GenerativeAiInferenceClient.chat
- `ChatDetails`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/generative_ai_inference/models/oci.generative_ai_inference.models.ChatDetails.html
- `GenericChatRequest`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/generative_ai_inference/models/oci.generative_ai_inference.models.GenericChatRequest.html

Methods and objects used:
- `oci.config.from_file(...)`: loads OCI SDK credentials/config.
- `GenerativeAiInferenceClient(config)`: creates the inference client.
- `client.chat(ChatDetails(...))`: asks a model to judge one evaluation case.
- `OnDemandServingMode(model_id=...)`: selects the judge model.
- `GenericChatRequest(...)`: carries judge prompt and generation settings.
- `SystemMessage`: JSON verdict instruction.
- `UserMessage`: golden case plus candidate output.
- `chat_response.choices[0].message.content[*].text`: generated JSON verdict.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from ..schemas import CandidateOutput, EvaluationCase
from .aws_bedrock import JudgeProviderError


@dataclass(frozen=True)
class OciJudgeConfig:
    """Runtime configuration for the OCI model judge adapter.

    Teaching note: this class contains provider deployment settings. The
    `EvaluationCase` stays provider-neutral so the same cases can be judged by
    NoopJudge, Bedrock, OCI, or a human-label workflow.
    """

    # OCI `ChatDetails.compartment_id`: authorization/billing boundary.
    compartment_id: str

    # OCI `OnDemandServingMode.model_id`: model used as judge.
    model_id: str

    # OCI SDK auth config. Defaults to the SDK's standard config lookup.
    config_file_path: str | None = None
    config_profile: str = "DEFAULT"

    # Optional service endpoint override.
    service_endpoint: str | None = None

    # OCI `SystemMessage`: tells the judge to return JSON.
    system_prompt: str = (
        "You are an evaluation judge. Return only JSON with keys: "
        "score, passed, reason."
    )

    # OCI `GenericChatRequest` generation settings.
    max_tokens: int = 400
    temperature: float | None = 0.0

    # OCI request metadata for observability.
    metadata: dict[str, str] = field(default_factory=dict)

    # OCI operation keyword argument for request tracing.
    opc_request_id: str | None = None


class OciGenerativeAiJudge:
    """Judge adapter that calls OCI Generative AI `chat()`.

    Teaching note: the output is still just `judge_verdict` metadata. The
    harness keeps deterministic checks and release gates separate from any
    provider-specific model judgment.
    """

    def __init__(
        self,
        config: OciJudgeConfig,
        client: Any | None = None,
        models: Any | None = None,
    ) -> None:
        """Create the judge with optional fake OCI client and model classes."""

        self.config = config
        self.client = client or self._create_client()
        self.models = models or self._load_models()

    def judge(self, case: EvaluationCase, output: CandidateOutput) -> dict[str, object]:
        """Return judge metadata for one case/output pair."""

        try:
            # Actual OCI Generative AI call. `_chat_details()` builds the SDK
            # model-object tree required by `client.chat()`.
            response = self.client.chat(
                self._chat_details(case, output),
                **self._operation_kwargs(case),
            )
        except Exception as exc:
            raise JudgeProviderError(f"OCI judge call failed: {exc}") from exc

        # Normalize provider text into the same dictionary shape returned by
        # other judge adapters.
        verdict = self._parse_verdict(self._extract_text(response.data.chat_response))
        return {
            "configured": True,
            "provider": "oci-generative-ai",
            "model": self.config.model_id,
            **verdict,
        }

    def _create_client(self) -> Any:
        """Create the real OCI Generative AI Inference client."""

        try:
            # Lazy import keeps the tests offline and dependency-light.
            import oci
            from oci.generative_ai_inference import GenerativeAiInferenceClient
        except ImportError as exc:
            raise JudgeProviderError("oci is required to use OciGenerativeAiJudge") from exc

        # Load OCI credentials from an explicit config file or the SDK default.
        if self.config.config_file_path:
            oci_config = oci.config.from_file(
                file_location=self.config.config_file_path,
                profile_name=self.config.config_profile,
            )
        else:
            oci_config = oci.config.from_file(profile_name=self.config.config_profile)

        options: dict[str, Any] = {}
        if self.config.service_endpoint:
            options["service_endpoint"] = self.config.service_endpoint
        return GenerativeAiInferenceClient(oci_config, **options)

    def _load_models(self) -> Any:
        """Load OCI SDK model classes used to construct chat requests."""

        try:
            # `models` contains ChatDetails, OnDemandServingMode,
            # GenericChatRequest, SystemMessage, UserMessage, and TextContent.
            from oci.generative_ai_inference import models
        except ImportError as exc:
            raise JudgeProviderError("oci is required to build OCI judge requests") from exc
        return models

    def _chat_details(self, case: EvaluationCase, output: CandidateOutput) -> Any:
        """Build OCI `ChatDetails` for judging."""

        # ChatDetails is the top-level OCI chat request:
        #   compartment_id -> OCI boundary
        #   serving_mode -> selected judge model
        #   chat_request -> messages and generation settings
        return self.models.ChatDetails(
            compartment_id=self.config.compartment_id,
            serving_mode=self.models.OnDemandServingMode(model_id=self.config.model_id),
            chat_request=self._chat_request(case, output),
        )

    def _chat_request(self, case: EvaluationCase, output: CandidateOutput) -> Any:
        """Build OCI `GenericChatRequest` for a judge call."""

        # GenericChatRequest mirrors a chat conversation. We send one system
        # message for the JSON contract and one user message for the case/output.
        kwargs: dict[str, Any] = {
            "api_format": self.models.GenericChatRequest.API_FORMAT_GENERIC,
            "messages": [
                # Provider-level instruction: return JSON with score/pass/reason.
                self.models.SystemMessage(
                    content=[self.models.TextContent(text=self.config.system_prompt)]
                ),
                # Request-specific evaluation packet.
                self.models.UserMessage(
                    content=[self.models.TextContent(text=self._prompt_text(case, output))]
                ),
            ],
            "max_tokens": self.config.max_tokens,
            "is_stream": False,
        }
        if self.config.temperature is not None:
            kwargs["temperature"] = self.config.temperature
        if self.config.metadata:
            kwargs["metadata"] = dict(self.config.metadata)
        return self.models.GenericChatRequest(**kwargs)

    def _prompt_text(self, case: EvaluationCase, output: CandidateOutput) -> str:
        """Build a compact judge prompt with the golden case and candidate output."""

        # The prompt is intentionally structured so reviewers can compare it to
        # deterministic checks in `checks.py`.
        return (
            f"case_id: {case.case_id}\n"
            f"input: {case.input}\n"
            f"expected_terms: {case.expected_terms}\n"
            f"forbidden_terms: {case.forbidden_terms}\n"
            f"source_text: {case.source_text}\n"
            f"expected_citations: {case.expected_citations}\n"
            f"candidate_text: {output.text}\n"
            f"candidate_citations: {output.citations}\n"
            "Return JSON only."
        )

    def _operation_kwargs(self, case: EvaluationCase) -> dict[str, Any]:
        """Build keyword arguments for `client.chat(...)`."""

        # `opc_request_id` lets OCI service logs be correlated with one case.
        return {"opc_request_id": self.config.opc_request_id or case.case_id}

    def _extract_text(self, chat_response: Any) -> str:
        """Extract generated text from OCI `GenericChatResponse`."""

        # OCI response shape:
        #   chat_response.choices[0].message.content[*].text
        if not chat_response.choices:
            raise JudgeProviderError("OCI judge response did not include choices")
        content = chat_response.choices[0].message.content or []
        text_blocks = [block.text for block in content if getattr(block, "text", None)]
        if not text_blocks:
            raise JudgeProviderError("OCI judge response did not include text")
        return "\n".join(text_blocks)

    def _parse_verdict(self, text: str) -> dict[str, object]:
        """Parse the model's JSON judge verdict."""

        # Production systems should validate this JSON with a schema and decide
        # how to handle malformed judge output.
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError as exc:
            raise JudgeProviderError("OCI judge returned invalid JSON") from exc
        return {
            "score": parsed.get("score"),
            "passed": parsed.get("passed"),
            "reason": parsed.get("reason", ""),
        }
