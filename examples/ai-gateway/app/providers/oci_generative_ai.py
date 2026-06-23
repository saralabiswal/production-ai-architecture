"""Optional OCI Generative AI provider adapter for the AI Gateway example.

This module is a learning reference for how the same provider-neutral gateway
contract can call Oracle Cloud Infrastructure Generative AI.

Actual OCI Python SDK API shown here:

    import oci
    from oci.generative_ai_inference import GenerativeAiInferenceClient
    from oci.generative_ai_inference import models

    config = oci.config.from_file("~/.oci/config", "DEFAULT")
    client = GenerativeAiInferenceClient(config)
    chat_details = models.ChatDetails(
        compartment_id="ocid1.compartment.oc1...",
        serving_mode=models.OnDemandServingMode(model_id="MODEL_ID"),
        chat_request=models.GenericChatRequest(
            api_format=models.GenericChatRequest.API_FORMAT_GENERIC,
            messages=[
                models.UserMessage(
                    content=[
                        models.TextContent(text="Summarize this support ticket")
                    ]
                )
            ],
            max_tokens=200,
            temperature=0.0,
        ),
    )
    response = client.chat(chat_details, opc_request_id="req_123")

This adapter wraps that OCI SDK shape in the local gateway contract:
- Gateway `Route.model` becomes `OnDemandServingMode(model_id=...)`.
- Gateway input becomes `GenericChatRequest.messages`.
- Gateway generation options become `GenericChatRequest.max_tokens`.
- OCI `chat_response.choices[0].message.content[*].text` becomes
  `ProviderResult.text`.
- OCI `chat_response.usage.prompt_tokens` and `completion_tokens` become local
  `Usage`.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..schemas import GatewayRequest, ProviderResult, Route, Usage
from .base import ProviderError


@dataclass(frozen=True)
class OciGenerativeAiConfig:
    """Runtime configuration for the OCI Generative AI chat adapter.

    Purpose: keep OCI-specific settings out of the gateway service. The gateway
    only knows it has a provider; this object knows how that provider should
    authenticate, where it should call, and how it should shape generation.
    """

    # OCI ChatDetails request field:
    #   ChatDetails(compartment_id="ocid1.compartment.oc1...")
    # This is required by OCI Generative AI inference.
    compartment_id: str

    # OCI SDK config loader:
    #   oci.config.from_file(file_location=config_file_path, profile_name=...)
    # If None, the OCI SDK uses its default config file location.
    config_file_path: str | None = None

    # OCI SDK config profile name, commonly "DEFAULT".
    config_profile: str = "DEFAULT"

    # GenerativeAiInferenceClient option:
    #   GenerativeAiInferenceClient(config, service_endpoint=...)
    # Keep this None unless you need to pin a specific inference endpoint.
    service_endpoint: str | None = None

    # OCI GenericChatRequest messages:
    #   SystemMessage(content=[TextContent(text="...")])
    # This is provider-level behavior instruction, separate from user input.
    system_prompt: str | None = None

    # OCI GenericChatRequest generation fields.
    temperature: float | None = 0.0
    top_p: float | None = None
    top_k: int | None = None
    stop: list[str] = field(default_factory=list)

    # OCI GenericChatRequest metadata:
    #   metadata={"tenant": "...", "route": "..."}
    # Use non-sensitive identifiers only.
    metadata: dict[str, str] = field(default_factory=dict)

    # OCI operation keyword argument:
    #   client.chat(chat_details, opc_request_id="...")
    # If None, the adapter uses GatewayRequest.request_id.
    opc_request_id: str | None = None


class OciGenerativeAiProvider:
    """Provider adapter that calls OCI Generative AI Inference `chat()`.

    Purpose: demonstrate how the gateway can integrate with OCI while preserving
    the local `ModelProvider.generate()` contract used by `GatewayService`.
    """

    def __init__(
        self,
        config: OciGenerativeAiConfig,
        name: str = "oci-generative-ai",
        client: Any | None = None,
        models: Any | None = None,
    ) -> None:
        """Create the provider with optional injected OCI client and models.

        `client` and `models` exist so tests can pass fakes. In production, omit
        them and the adapter will lazy-load the OCI SDK and build real SDK model
        objects.
        """

        self.name = name
        self.config = config
        self.client = client or self._create_client()
        self.models = models or self._load_models()

    def generate(self, request: GatewayRequest, route: Route) -> ProviderResult:
        """Sequence 13d/17d/18d: call OCI chat and normalize the response.

        Purpose: translate the gateway's provider-neutral request into OCI SDK
        objects, call `GenerativeAiInferenceClient.chat()`, then translate OCI's
        response back into `ProviderResult`.
        """

        chat_details = self._chat_details(request, route)
        try:
            # Actual OCI SDK API call.
            #
            # The method signature is:
            #   client.chat(chat_details, opc_request_id=...)
            #
            # `chat_details` is an OCI SDK `ChatDetails` object containing:
            #   compartment_id
            #   serving_mode=OnDemandServingMode(model_id=...)
            #   chat_request=GenericChatRequest(...)
            response = self.client.chat(
                chat_details,
                **self._operation_kwargs(request),
            )
        except Exception as exc:
            # Production code would usually catch `oci.exceptions.ServiceError`
            # separately for retry, rate-limit, and status-code handling. This
            # example keeps OCI optional and exposes provider-neutral failure.
            raise ProviderError(f"{self.name} chat call failed: {exc}") from exc

        # OCI SDK returns a Response object whose `.data` is `ChatResult`.
        # Relevant response shape:
        #   response.data.chat_response.choices[0].message.content[*].text
        #   response.data.chat_response.usage.prompt_tokens
        #   response.data.chat_response.usage.completion_tokens
        data = response.data
        chat_response = data.chat_response
        text = self._extract_text(chat_response)
        usage = self._extract_usage(chat_response)
        first_choice = chat_response.choices[0] if chat_response.choices else None
        return ProviderResult(
            text=text,
            usage=usage,
            raw={
                "provider": self.name,
                "model": route.model,
                "oci": {
                    "model_id": getattr(data, "model_id", None),
                    "model_version": getattr(data, "model_version", None),
                    "finish_reason": getattr(first_choice, "finish_reason", None),
                },
            },
        )

    def _create_client(self) -> Any:
        """Create the real OCI Generative AI Inference client.

        Actual SDK classes:
        - `oci.config.from_file(...)`
        - `oci.generative_ai_inference.GenerativeAiInferenceClient(...)`
        """

        try:
            import oci
            from oci.generative_ai_inference import GenerativeAiInferenceClient
        except ImportError as exc:
            raise ProviderError("oci is required to use OciGenerativeAiProvider") from exc

        if self.config.config_file_path:
            oci_config = oci.config.from_file(
                file_location=self.config.config_file_path,
                profile_name=self.config.config_profile,
            )
        else:
            oci_config = oci.config.from_file(profile_name=self.config.config_profile)

        client_options: dict[str, Any] = {}
        if self.config.service_endpoint:
            client_options["service_endpoint"] = self.config.service_endpoint
        return GenerativeAiInferenceClient(oci_config, **client_options)

    def _load_models(self) -> Any:
        """Load OCI SDK model classes used to build the chat request."""

        try:
            from oci.generative_ai_inference import models
        except ImportError as exc:
            raise ProviderError("oci is required to build OCI chat request models") from exc
        return models

    def _chat_details(self, request: GatewayRequest, route: Route) -> Any:
        """Build the OCI `ChatDetails` request object.

        Purpose: isolate OCI SDK request construction from gateway orchestration.
        `route.model` maps to OCI `OnDemandServingMode(model_id=...)`.
        """

        if not self.config.compartment_id:
            raise ProviderError("OCI compartment_id is required")

        return self.models.ChatDetails(
            compartment_id=self.config.compartment_id,
            serving_mode=self.models.OnDemandServingMode(model_id=route.model),
            chat_request=self._chat_request(request),
        )

    def _chat_request(self, request: GatewayRequest) -> Any:
        """Build the OCI `GenericChatRequest` object.

        OCI uses SDK model objects instead of plain dictionaries here:
        - `GenericChatRequest`
        - `SystemMessage`
        - `UserMessage`
        - `TextContent`
        """

        kwargs: dict[str, Any] = {
            "api_format": self.models.GenericChatRequest.API_FORMAT_GENERIC,
            "messages": self._messages(request),
            "max_tokens": request.options.max_output_tokens,
            "is_stream": False,
        }
        if self.config.temperature is not None:
            kwargs["temperature"] = self.config.temperature
        if self.config.top_p is not None:
            kwargs["top_p"] = self.config.top_p
        if self.config.top_k is not None:
            kwargs["top_k"] = self.config.top_k
        if self.config.stop:
            kwargs["stop"] = list(self.config.stop)
        if self.config.metadata:
            kwargs["metadata"] = dict(self.config.metadata)
        return self.models.GenericChatRequest(**kwargs)

    def _messages(self, request: GatewayRequest) -> list[Any]:
        """Build OCI chat messages from system instruction and user input."""

        messages: list[Any] = []
        if self.config.system_prompt:
            messages.append(
                self.models.SystemMessage(
                    content=[self.models.TextContent(text=self.config.system_prompt)]
                )
            )
        messages.append(
            self.models.UserMessage(
                content=[self.models.TextContent(text=self._prompt_text(request))]
            )
        )
        return messages

    def _prompt_text(self, request: GatewayRequest) -> str:
        """Combine gateway task and content into one OCI `TextContent` value."""

        parts = [request.input.task.strip()]
        if request.input.content.strip():
            parts.append(request.input.content.strip())
        return "\n".join(part for part in parts if part)

    def _operation_kwargs(self, request: GatewayRequest) -> dict[str, Any]:
        """Build keyword arguments for `client.chat(...)`."""

        return {"opc_request_id": self.config.opc_request_id or request.request_id}

    def _extract_text(self, chat_response: Any) -> str:
        """Extract generated text from OCI `GenericChatResponse`.

        OCI response shape used here:

            chat_response.choices[0].message.content[*].text
        """

        if not chat_response.choices:
            raise ProviderError(f"{self.name} response did not include choices")

        content = chat_response.choices[0].message.content or []
        text_blocks = [block.text for block in content if getattr(block, "text", None)]
        if not text_blocks:
            raise ProviderError(f"{self.name} response did not include text output")
        return "\n".join(text_blocks)

    def _extract_usage(self, chat_response: Any) -> Usage:
        """Map OCI usage counters into the gateway-neutral `Usage` dataclass."""

        usage = getattr(chat_response, "usage", None)
        if usage is None and chat_response.choices:
            usage = getattr(chat_response.choices[0], "usage", None)
        return Usage(
            input_tokens=int(getattr(usage, "prompt_tokens", 0) or 0),
            output_tokens=int(getattr(usage, "completion_tokens", 0) or 0),
        )
