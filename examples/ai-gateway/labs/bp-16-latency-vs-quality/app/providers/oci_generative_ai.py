"""Optional OCI Generative AI adapter for the Latency Quality Router lab.

This module is a learning reference for how the lab's provider-neutral
`ModelProvider` contract can call Oracle Cloud Infrastructure Generative AI.
It is not used by the default workbench, which stays offline with
`MockLatencyProvider`.

Official API documentation:
- `GenerativeAiInferenceClient.chat(...)`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/generative_ai_inference/client/oci.generative_ai_inference.GenerativeAiInferenceClient.html
- `ChatDetails`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/generative_ai_inference/models/oci.generative_ai_inference.models.ChatDetails.html
- `GenericChatRequest`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/generative_ai_inference/models/oci.generative_ai_inference.models.GenericChatRequest.html

Actual OCI SDK shape shown here:

    client = GenerativeAiInferenceClient(config)
    chat_details = models.ChatDetails(
        compartment_id="ocid1.compartment.oc1...",
        serving_mode=models.OnDemandServingMode(model_id="cohere.command-r-plus"),
        chat_request=models.GenericChatRequest(
            api_format=models.GenericChatRequest.API_FORMAT_GENERIC,
            messages=[models.UserMessage(content=[models.TextContent(text="...")])],
            max_tokens=512,
            temperature=0.0,
        ),
    )
    response = client.chat(chat_details, opc_request_id="req_123")
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re
from dataclasses import dataclass, field
from time import perf_counter
from typing import Any

from ..schemas import LatencyQualityRequest, ModelRoute, ProviderResult, RetrievedContext
from .base import ProviderError


@dataclass(frozen=True)
class OciLatencyConfig:
    """Runtime configuration for the OCI Generative AI chat adapter."""

    compartment_id: str
    config_file_path: str | None = None
    config_profile: str = "DEFAULT"
    service_endpoint: str | None = None
    system_prompt: str = (
        "You are serving a latency-quality router. Answer using supplied "
        "context when present, and cite source chunk IDs exactly."
    )
    max_tokens: int = 512
    temperature: float | None = 0.0
    top_p: float | None = None
    top_k: int | None = None
    stop: list[str] = field(default_factory=list)
    metadata: dict[str, str] = field(default_factory=dict)
    opc_request_id: str | None = None
    default_confidence: float = 0.82


class OciGenerativeAiLatencyProvider:
    """Provider adapter that calls OCI Generative AI Inference `chat()`.

    Purpose: show how a real OCI model route can preserve the same
    provider-neutral contract used by the mock provider.
    """

    def __init__(
        self,
        config: OciLatencyConfig,
        name: str = "oci-generative-ai",
        client: Any | None = None,
        models: Any | None = None,
    ) -> None:
        """Create the provider with optional injected OCI client and models."""

        self.name = name
        self.config = config
        self.client = client or self._create_client()
        self.models = models or self._load_models()
        self.call_count = 0

    def generate(
        self,
        request: LatencyQualityRequest,
        route: ModelRoute,
        contexts: list[RetrievedContext],
    ) -> ProviderResult:
        """Sequence 19-20: call OCI chat and normalize the response."""

        self.call_count += 1
        chat_details = self._chat_details(request, route, contexts)
        start = perf_counter()
        try:
            # Actual OCI SDK API call:
            #   client.chat(chat_details, opc_request_id=...)
            response = self.client.chat(chat_details, **self._operation_kwargs(request))
        except Exception as exc:
            raise ProviderError(f"{self.name} chat call failed: {exc}") from exc
        elapsed_ms = int((perf_counter() - start) * 1000)

        chat_response = response.data.chat_response
        text = self._extract_text(chat_response)
        usage = self._extract_usage(chat_response)
        return ProviderResult(
            text=text,
            citations=self._extract_citations(text, contexts),
            confidence=self.config.default_confidence,
            latency_ms=elapsed_ms,
            input_tokens=usage["input_tokens"],
            output_tokens=usage["output_tokens"],
        )

    def _create_client(self) -> Any:
        """Create the real OCI Generative AI Inference client."""

        try:
            import oci
            from oci.generative_ai_inference import GenerativeAiInferenceClient
        except ImportError as exc:
            raise ProviderError("oci is required to use OciGenerativeAiLatencyProvider") from exc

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

    def _chat_details(
        self,
        request: LatencyQualityRequest,
        route: ModelRoute,
        contexts: list[RetrievedContext],
    ) -> Any:
        """Build the OCI `ChatDetails` request object."""

        return self.models.ChatDetails(
            compartment_id=self.config.compartment_id,
            serving_mode=self.models.OnDemandServingMode(model_id=route.model),
            chat_request=self._chat_request(request, contexts),
        )

    def _chat_request(self, request: LatencyQualityRequest, contexts: list[RetrievedContext]) -> Any:
        """Build the OCI `GenericChatRequest` object."""

        kwargs: dict[str, Any] = {
            "api_format": self.models.GenericChatRequest.API_FORMAT_GENERIC,
            "messages": self._messages(request, contexts),
            "max_tokens": self.config.max_tokens,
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
        metadata = self._metadata(request)
        if metadata:
            kwargs["metadata"] = metadata
        return self.models.GenericChatRequest(**kwargs)

    def _messages(self, request: LatencyQualityRequest, contexts: list[RetrievedContext]) -> list[Any]:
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
                content=[self.models.TextContent(text=self._prompt_text(request, contexts))]
            )
        )
        return messages

    def _prompt_text(self, request: LatencyQualityRequest, contexts: list[RetrievedContext]) -> str:
        """Combine task, latency constraints, risk, and retrieved context."""

        lines = [
            f"Task type: {request.task.type}",
            f"Latency budget ms: {request.constraints.latency_budget_ms}",
            f"Quality tier: {request.constraints.quality_tier}",
            f"Risk tier: {request.risk.tier}",
            "",
            "User content:",
            request.task.content.strip(),
        ]
        if contexts:
            lines.extend(["", "Retrieved context. Cite chunk IDs exactly:"])
            for context in contexts:
                lines.append(f"- [{context.chunk_id}] {context.text} Source: {context.source_uri}")
        return "\n".join(line for line in lines if line is not None)

    def _metadata(self, request: LatencyQualityRequest) -> dict[str, str]:
        """Build non-sensitive OCI request metadata."""

        metadata = {
            "tenant_id": request.tenant_id,
            "request_id": request.request_id,
        }
        metadata.update(self.config.metadata)
        return metadata

    def _operation_kwargs(self, request: LatencyQualityRequest) -> dict[str, Any]:
        """Build keyword arguments for `client.chat(...)`."""

        return {"opc_request_id": self.config.opc_request_id or request.request_id}

    def _extract_text(self, chat_response: Any) -> str:
        """Extract generated text from OCI `GenericChatResponse`."""

        if not getattr(chat_response, "choices", None):
            raise ProviderError(f"{self.name} response did not include choices")

        content = chat_response.choices[0].message.content or []
        text_blocks = [block.text for block in content if getattr(block, "text", None)]
        if not text_blocks:
            raise ProviderError(f"{self.name} response did not include text output")
        return "\n".join(text_blocks)

    def _extract_usage(self, chat_response: Any) -> dict[str, int]:
        """Map OCI usage counters into provider-neutral token counters."""

        usage = getattr(chat_response, "usage", None)
        if usage is None and getattr(chat_response, "choices", None):
            usage = getattr(chat_response.choices[0], "usage", None)
        return {
            "input_tokens": int(getattr(usage, "prompt_tokens", 0) or 0),
            "output_tokens": int(getattr(usage, "completion_tokens", 0) or 0),
        }

    def _extract_citations(self, text: str, contexts: list[RetrievedContext]) -> list[str]:
        """Extract cited source chunk IDs from provider text."""

        citations: list[str] = []
        for context in contexts:
            if re.search(rf"(?<!\w){re.escape(context.chunk_id)}(?!\w)", text):
                citations.append(context.chunk_id)
        return citations
