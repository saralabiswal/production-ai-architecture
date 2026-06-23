"""Optional Oracle Cloud Infrastructure Generative AI answer generator.

Actual Oracle Cloud Infrastructure Python Software Development Kit Application
Programming Interface shown here:

    response = client.chat(
        models.ChatDetails(
            compartment_id="ocid1.compartment.oc1...",
            serving_mode=models.OnDemandServingMode(model_id="MODEL_ID"),
            chat_request=models.GenericChatRequest(
                api_format=models.GenericChatRequest.API_FORMAT_GENERIC,
                messages=[
                    models.SystemMessage(
                        content=[models.TextContent(text="Answer from sources only.")]
                    ),
                    models.UserMessage(
                        content=[models.TextContent(text="Question and sources...")]
                    ),
                ],
                max_tokens=500,
                temperature=0.0,
            ),
        )
    )

Application Programming Interface docs used for actual implementation:
- `GenerativeAiInferenceClient.chat`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/generative_ai_inference/client/oci.generative_ai_inference.GenerativeAiInferenceClient.html#oci.generative_ai_inference.GenerativeAiInferenceClient.chat
- `ChatDetails`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/generative_ai_inference/models/oci.generative_ai_inference.models.ChatDetails.html
- `GenericChatRequest`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/generative_ai_inference/models/oci.generative_ai_inference.models.GenericChatRequest.html

Methods and objects used:
- `oci.config.from_file(...)`: loads Oracle Cloud Infrastructure Software Development Kit credentials/config.
- `GenerativeAiInferenceClient(config)`: creates the inference client.
- `client.chat(ChatDetails(...))`: sends retrieved context to the model.
- `OnDemandServingMode(model_id=...)`: selects the answer-generation model.
- `GenericChatRequest(...)`: carries system/user messages and generation settings.
- `SystemMessage`: source-grounding instruction.
- `UserMessage`: user question, citation IDs, and retrieved source chunks.
- `chat_response.choices[0].message.content[*].text`: generated grounded answer.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..schemas import Citation, QueryRequest, RetrievalHit
from .aws_bedrock import RagProviderError


@dataclass(frozen=True)
class OciRagConfig:
    """Runtime configuration for the Oracle Cloud Infrastructure answer generator.

    Teaching note: Oracle Cloud Infrastructure requires the compartment and
    selected model at the provider layer. The Retrieval-Augmented Generation
    query remains provider-neutral.
    """

    # Oracle Cloud Infrastructure `ChatDetails.compartment_id`:
    # authorization/billing boundary.
    compartment_id: str

    # Oracle Cloud Infrastructure `OnDemandServingMode.model_id`: model that
    # writes the final answer.
    model_id: str

    # Oracle Cloud Infrastructure Software Development Kit auth config
    # path/profile. Defaults to normal Software Development Kit config lookup.
    config_file_path: str | None = None
    config_profile: str = "DEFAULT"

    # Optional endpoint override for private endpoints or explicit regions.
    service_endpoint: str | None = None

    # Oracle Cloud Infrastructure `SystemMessage`: grounding contract for the model.
    system_prompt: str = (
        "Answer the question using only the provided retrieved sources. "
        "Do not invent facts. Keep the answer concise."
    )

    # Oracle Cloud Infrastructure `GenericChatRequest` generation settings.
    max_tokens: int = 500
    temperature: float | None = 0.0
    top_p: float | None = None

    # Oracle Cloud Infrastructure chat metadata for tracing. Keep source text
    # out of metadata.
    metadata: dict[str, str] = field(default_factory=dict)

    # Oracle Cloud Infrastructure operation keyword argument for request tracing.
    opc_request_id: str | None = None


class OciGenerativeAiRagAnswerGenerator:
    """Answer generator that calls Oracle Cloud Infrastructure Generative AI.

    Teaching note: this class is the only Oracle Cloud Infrastructure-specific
    part of the Retrieval-Augmented Generation answer path. The service still
    owns access control, conflict detection, and citations before this adapter is
    called.
    """

    def __init__(
        self,
        config: OciRagConfig,
        client: Any | None = None,
        models: Any | None = None,
    ) -> None:
        """Create the generator with optional fake Oracle Cloud Infrastructure client and model classes."""

        self.config = config
        self.client = client or self._create_client()
        self.models = models or self._load_models()

    def generate(
        self,
        request: QueryRequest,
        hits: list[RetrievalHit],
        citations: list[Citation],
    ) -> str:
        """Generate a grounded answer from retrieved chunks."""

        try:
            # Actual Oracle Cloud Infrastructure Generative AI call.
            #
            # Unlike Bedrock, Oracle Cloud Infrastructure uses Software
            # Development Kit model objects. `_chat_details()` creates the
            # `ChatDetails` tree expected by `client.chat()`.
            response = self.client.chat(
                self._chat_details(request, hits, citations),
                **self._operation_kwargs(),
            )
        except Exception as exc:
            raise RagProviderError(
                f"Oracle Cloud Infrastructure Retrieval-Augmented Generation failed: {exc}"
            ) from exc
        # Normalize Oracle Cloud Infrastructure's chat response into one answer
        # string for RagAnswer.
        return self._extract_text(response.data.chat_response)

    def _create_client(self) -> Any:
        """Create the real Oracle Cloud Infrastructure Generative AI Inference client."""

        try:
            # Lazy import keeps the example runnable without Oracle Cloud
            # Infrastructure libraries installed.
            import oci
            from oci.generative_ai_inference import GenerativeAiInferenceClient
        except ImportError as exc:
            raise RagProviderError("oci is required to use OciGenerativeAiRagAnswerGenerator") from exc

        # Oracle Cloud Infrastructure Software Development Kit credential
        # loading. Production deployments may also use instance principals or
        # workload identity; this example shows config file loading because it is
        # easiest to read.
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
        """Load Oracle Cloud Infrastructure Software Development Kit model classes."""

        try:
            # The `models` module provides ChatDetails, OnDemandServingMode,
            # GenericChatRequest, SystemMessage, UserMessage, and TextContent.
            from oci.generative_ai_inference import models
        except ImportError as exc:
            raise RagProviderError(
                "oci is required to build Oracle Cloud Infrastructure Retrieval-Augmented Generation requests"
            ) from exc
        return models

    def _chat_details(
        self,
        request: QueryRequest,
        hits: list[RetrievalHit],
        citations: list[Citation],
    ) -> Any:
        """Build Oracle Cloud Infrastructure `ChatDetails` for grounded generation."""

        # ChatDetails wraps the full Oracle Cloud Infrastructure request:
        #   compartment_id -> Oracle Cloud Infrastructure boundary
        #   serving_mode -> selected model
        #   chat_request -> messages and generation options
        return self.models.ChatDetails(
            compartment_id=self.config.compartment_id,
            serving_mode=self.models.OnDemandServingMode(model_id=self.config.model_id),
            chat_request=self._chat_request(request, hits, citations),
        )

    def _chat_request(
        self,
        request: QueryRequest,
        hits: list[RetrievalHit],
        citations: list[Citation],
    ) -> Any:
        """Build Oracle Cloud Infrastructure `GenericChatRequest` with source-grounded messages."""

        # GenericChatRequest is the Oracle Cloud Infrastructure chat payload.
        # The system message carries the grounding instruction; the user message
        # carries query + sources.
        kwargs: dict[str, Any] = {
            "api_format": self.models.GenericChatRequest.API_FORMAT_GENERIC,
            "messages": [
                # Provider-level instruction: answer only from retrieved sources.
                self.models.SystemMessage(
                    content=[self.models.TextContent(text=self.config.system_prompt)]
                ),
                # Request-specific context: question, citation IDs, source text.
                self.models.UserMessage(
                    content=[self.models.TextContent(text=self._prompt_text(request, hits, citations))]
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

    def _prompt_text(
        self,
        request: QueryRequest,
        hits: list[RetrievalHit],
        citations: list[Citation],
    ) -> str:
        """Build a source-grounded prompt from retrieved chunks."""

        # Include chunk IDs in the prompt so the model can reference the same
        # evidence identifiers returned in the final citations.
        source_lines = []
        for index, hit in enumerate(hits, start=1):
            chunk = hit.chunk
            source_lines.append(
                f"[{index}] title={chunk.title} chunk_id={chunk.chunk_id} text={chunk.text}"
            )
        citation_ids = ", ".join(citation.chunk_id for citation in citations)
        return (
            f"Question: {request.query}\n"
            f"Required citation chunk IDs: {citation_ids}\n"
            "Retrieved sources:\n"
            + "\n".join(source_lines)
        )

    def _operation_kwargs(self) -> dict[str, Any]:
        """Build keyword arguments for `client.chat(...)`."""

        # `opc_request_id` helps correlate client logs with Oracle Cloud
        # Infrastructure service logs.
        if not self.config.opc_request_id:
            return {}
        return {"opc_request_id": self.config.opc_request_id}

    def _extract_text(self, chat_response: Any) -> str:
        """Extract generated text from Oracle Cloud Infrastructure `GenericChatResponse`."""

        # Oracle Cloud Infrastructure response shape:
        #   chat_response.choices[0].message.content[*].text
        if not chat_response.choices:
            raise RagProviderError(
                "Oracle Cloud Infrastructure Retrieval-Augmented Generation response did not include choices"
            )
        content = chat_response.choices[0].message.content or []
        text_blocks = [block.text for block in content if getattr(block, "text", None)]
        if not text_blocks:
            raise RagProviderError(
                "Oracle Cloud Infrastructure Retrieval-Augmented Generation response did not include text"
            )
        return "\n".join(text_blocks)
