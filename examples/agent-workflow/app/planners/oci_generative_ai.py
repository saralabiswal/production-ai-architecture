"""Optional OCI Generative AI planner for the Agent Workflow example.

Actual OCI Python SDK API shown here:

    import oci
    from oci.generative_ai_inference import GenerativeAiInferenceClient, models

    config = oci.config.from_file("~/.oci/config", "DEFAULT")
    client = GenerativeAiInferenceClient(config)
    response = client.chat(
        models.ChatDetails(
            compartment_id="ocid1.compartment.oc1...",
            serving_mode=models.OnDemandServingMode(model_id="MODEL_ID"),
            chat_request=models.GenericChatRequest(
                api_format=models.GenericChatRequest.API_FORMAT_GENERIC,
                messages=[
                    models.SystemMessage(
                        content=[models.TextContent(text="Return only JSON.")]
                    ),
                    models.UserMessage(
                        content=[models.TextContent(text="Goal: summarize issue")]
                    ),
                ],
                max_tokens=800,
                temperature=0.0,
            ),
        )
    )

The adapter parses the model's JSON into local `PlanStep` objects.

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
- `client.chat(ChatDetails(...))`: asks a model to generate the JSON plan.
- `OnDemandServingMode(model_id=...)`: selects the planner model.
- `GenericChatRequest(...)`: carries messages and generation settings.
- `SystemMessage` and `UserMessage`: separate instructions from request input.
- `chat_response.choices[0].message.content[*].text`: generated JSON plan text.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from ..schemas import PlanStep, WorkflowRequest
from .aws_bedrock import PlannerProviderError


@dataclass(frozen=True)
class OciPlannerConfig:
    """Runtime configuration for the OCI planner adapter.

    Teaching note: OCI needs both tenancy context (`compartment_id`) and model
    selection (`model_id`). Those are deployment choices, so they live in config
    rather than in the user-facing workflow request.
    """

    # OCI `ChatDetails.compartment_id`: required compartment where the inference
    # request is authorized and billed.
    compartment_id: str

    # OCI `OnDemandServingMode.model_id`: selected model for planning.
    model_id: str

    # OCI SDK authentication config. If no path is supplied, the SDK uses its
    # default config file lookup.
    config_file_path: str | None = None
    config_profile: str = "DEFAULT"

    # Optional endpoint override for regions or private endpoints.
    service_endpoint: str | None = None

    # OCI `SystemMessage`: tells the model to return JSON plan steps.
    system_prompt: str = (
        "You create bounded agent workflow plans. Return only a JSON array. "
        "Each item must include step_id, tool_name, purpose, and input."
    )

    # OCI `GenericChatRequest` generation settings.
    max_tokens: int = 800
    temperature: float | None = 0.0
    top_p: float | None = None

    # OCI request metadata for provider-side tracing. Keep this non-sensitive.
    metadata: dict[str, str] = field(default_factory=dict)

    # OCI operation keyword argument for request tracing.
    opc_request_id: str | None = None


class OciGenerativeAiPlanner:
    """Planner adapter that calls OCI Generative AI `chat()`.

    Teaching note: OCI's Python SDK builds request objects such as
    `ChatDetails`, `GenericChatRequest`, `SystemMessage`, and `UserMessage`.
    That differs from the Bedrock adapter, which sends plain dictionaries.
    """

    def __init__(
        self,
        config: OciPlannerConfig,
        client: Any | None = None,
        models: Any | None = None,
    ) -> None:
        """Create a planner with optional fake OCI client and model classes."""

        self.config = config
        self.client = client or self._create_client()
        self.models = models or self._load_models()

    def plan(self, request: WorkflowRequest) -> list[PlanStep]:
        """Create a bounded workflow plan using OCI Generative AI."""

        try:
            # Step 1: actual OCI Generative AI call.
            #
            # `client.chat()` receives a `ChatDetails` object, not a raw dict.
            # The object contains compartment, serving mode, and chat request.
            response = self.client.chat(
                self._chat_details(request),
                opc_request_id=self.config.opc_request_id or request.request_id,
            )
        except Exception as exc:
            raise PlannerProviderError(f"OCI planner call failed: {exc}") from exc

        # Step 2: OCI returns a response object. Its generated text lives under
        # `response.data.chat_response`. We extract that text and parse it into
        # local `PlanStep` objects.
        return self._parse_steps(self._extract_text(response.data.chat_response))

    def _create_client(self) -> Any:
        """Create the real OCI Generative AI Inference client."""

        try:
            # Lazy import keeps the repository runnable without OCI installed.
            # Tests inject fake clients and fake model classes instead.
            import oci
            from oci.generative_ai_inference import GenerativeAiInferenceClient
        except ImportError as exc:
            raise PlannerProviderError("oci is required to use OciGenerativeAiPlanner") from exc

        # The OCI SDK can load credentials from an explicit config path/profile
        # or from its default config location.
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
            # `models` holds SDK classes such as ChatDetails, TextContent, and
            # UserMessage. We keep this import lazy for the same reason as the
            # client import above.
            from oci.generative_ai_inference import models
        except ImportError as exc:
            raise PlannerProviderError("oci is required to build OCI planner requests") from exc
        return models

    def _chat_details(self, request: WorkflowRequest) -> Any:
        """Build OCI `ChatDetails` for a planner call."""

        # ChatDetails is the top-level OCI request object:
        #   compartment_id -> OCI authorization/billing boundary
        #   serving_mode -> selected model
        #   chat_request -> actual messages and generation options
        return self.models.ChatDetails(
            compartment_id=self.config.compartment_id,
            serving_mode=self.models.OnDemandServingMode(model_id=self.config.model_id),
            chat_request=self._chat_request(request),
        )

    def _chat_request(self, request: WorkflowRequest) -> Any:
        """Build OCI `GenericChatRequest` with system and user messages."""

        # GenericChatRequest is the provider-neutral chat request shape inside
        # OCI Generative AI. It contains explicit SDK message objects.
        kwargs: dict[str, Any] = {
            "api_format": self.models.GenericChatRequest.API_FORMAT_GENERIC,
            "messages": [
                # SystemMessage holds the planning contract: return JSON only.
                self.models.SystemMessage(
                    content=[self.models.TextContent(text=self.config.system_prompt)]
                ),
                # UserMessage holds the request-specific goal and allowed tools.
                self.models.UserMessage(
                    content=[self.models.TextContent(text=self._prompt_text(request))]
                ),
            ],
            "max_tokens": self.config.max_tokens,
            "is_stream": False,
        }
        if self.config.temperature is not None:
            kwargs["temperature"] = self.config.temperature
        if self.config.top_p is not None:
            kwargs["top_p"] = self.config.top_p
        if self.config.metadata:
            kwargs["metadata"] = dict(self.config.metadata)
        return self.models.GenericChatRequest(**kwargs)

    def _prompt_text(self, request: WorkflowRequest) -> str:
        """Build the planner prompt from the workflow request."""

        # The prompt gives the model enough workflow context to plan, while the
        # policy layer still validates the generated plan before any tool runs.
        return (
            "Create a bounded plan for this workflow request.\n"
            f"tenant_id: {request.tenant_id}\n"
            f"user_id: {request.user_id}\n"
            f"risk_tier: {request.risk_tier}\n"
            f"goal: {request.goal}\n"
            "Allowed tools: search_knowledge, draft_response, create_ticket\n"
            "Return JSON only."
        )

    def _extract_text(self, chat_response: Any) -> str:
        """Extract generated text from OCI `GenericChatResponse`."""

        # OCI chat response shape:
        #   chat_response.choices[0].message.content[*].text
        # The generated JSON plan is expected in the first choice.
        if not chat_response.choices:
            raise PlannerProviderError("OCI planner response did not include choices")
        content = chat_response.choices[0].message.content or []
        text_blocks = [block.text for block in content if getattr(block, "text", None)]
        if not text_blocks:
            raise PlannerProviderError("OCI planner response did not include text")
        return "\n".join(text_blocks)

    def _parse_steps(self, text: str) -> list[PlanStep]:
        """Parse provider JSON into local `PlanStep` dataclasses."""

        # This is the trust boundary. The provider returns text; the workflow
        # needs typed `PlanStep` objects that policy and tests can inspect.
        try:
            raw_steps = json.loads(text)
        except json.JSONDecodeError as exc:
            raise PlannerProviderError("OCI planner returned invalid JSON") from exc

        if not isinstance(raw_steps, list):
            raise PlannerProviderError("OCI planner must return a JSON array")

        return [
            PlanStep(
                step_id=str(item["step_id"]),
                tool_name=str(item["tool_name"]),
                purpose=str(item["purpose"]),
                input=dict(item.get("input", {})),
            )
            for item in raw_steps
        ]
